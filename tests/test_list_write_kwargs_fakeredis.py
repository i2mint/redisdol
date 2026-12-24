"""``write_kwargs`` holds for lists as it does for strings."""

from datetime import datetime, timedelta, timezone
from enum import IntEnum
from time import sleep, time

import pytest
from fakeredis import FakeRedis
from redis.client import Pipeline
from redis.exceptions import RedisError

from redisdol import RedisPersister, store_from_source


@pytest.fixture
def source():
    return FakeRedis()


def _store(source, **write_kwargs):
    store = store_from_source(source, RedisPersister)
    store.write_kwargs = write_kwargs
    return store


@pytest.mark.parametrize("value", ["text", ["a", "b"]])
@pytest.mark.parametrize(
    "write_kwargs",
    [
        dict(ex=100),
        dict(px=100_000),
        dict(ex=timedelta(seconds=100)),
        dict(px=timedelta(seconds=100)),
        dict(exat=int(time()) + 100),
        dict(exat=str(int(time()) + 100)),
        dict(ex="0100"),
        dict(pxat=(int(time()) + 100) * 1000),
        dict(exat=datetime.now(timezone.utc) + timedelta(seconds=100)),
        dict(pxat=datetime.now(timezone.utc) + timedelta(seconds=100)),
    ],
)
def test_an_expiry_is_set(source, value, write_kwargs):
    _store(source, **write_kwargs)["k"] = value
    assert 90 < source.ttl("k") <= 100


@pytest.mark.parametrize("value", ["text", ["a", "b"]])
def test_nx_writes_only_a_new_key_and_xx_only_an_old_one(source, value):
    _store(source, xx=True)["k"] = value
    assert not source.exists("k")
    _store(source, nx=True)["k"] = value
    assert source.exists("k")
    source.set("k", "old")
    _store(source, nx=True)["k"] = value
    assert source.get("k") == b"old"
    _store(source, xx=True)["k"] = value
    assert source.type("k") == (b"string" if value == "text" else b"list")


@pytest.mark.parametrize("value", ["text", ["a", "b"]])
@pytest.mark.parametrize("keepttl", [True, False])
def test_the_old_expiry_is_kept_on_request_only(source, value, keepttl):
    source.set("k", "old", ex=100)
    _store(source, keepttl=keepttl)["k"] = value
    assert (source.ttl("k") > 90) is keepttl


def test_a_list_is_replaced(source):
    store = _store(source)
    store["k"] = ["a", "b"]
    store["k"] = ["c"]
    assert list(store["k"]) == [b"c"] and source.ttl("k") == -1


SOON = int(time()) + 100


class Moment(IntEnum):
    SOON = SOON


class IntegerLike:
    """As ``np.int64`` is: an integer for ``operator.index``, not an ``int``."""

    def __index__(self):
        return SOON


@pytest.mark.parametrize("value", ["text", ["a", "b"]])
@pytest.mark.parametrize(
    "write_kwargs",
    [
        dict(ex=0),
        dict(ex=-1),
        dict(ex=1.5),
        dict(ex="abc"),
        dict(px=0),
        dict(ex=timedelta(milliseconds=5)),
        dict(px=2**63),
        dict(px=2**63 - 1),
        dict(ex=2**62),
        dict(exat=2**62),
        dict(bogus=None),
        dict(exat=time() + 100.5),
        dict(pxat=(time() + 100) * 1000),
        dict(exat=0),
        dict(exat="abc"),
        dict(exat=datetime(1950, 1, 1, tzinfo=timezone.utc)),
        *(dict([(k, v)]) for k in ("ex", "px", "exat", "pxat") for v in (True, False)),
        *(dict([(k, IntegerLike())]) for k in ("ex", "px", "exat", "pxat")),
        dict(ex=Moment.SOON),
        dict(exat=Moment.SOON),
        dict(exat=f" {SOON} "),
        dict(exat=f"+{SOON}"),
        dict(exat=f"0{SOON}"),
        dict(exat=f"{SOON:_}"),
        dict(exat=f"0{SOON}".encode()),
        dict(pxat=f"{SOON}_000"),
        dict(exat=timedelta(seconds=SOON)),
        dict(pxat=timedelta(seconds=SOON)),
        dict(ex=1, px=1),
        dict(ex=1, keepttl=True),
        dict(nx=True, xx=True),
        dict(no_such_option=1),
    ],
)
def test_options_that_set_refuses_leave_the_old_value(source, value, write_kwargs):
    source.set("k", "old", ex=100)
    with pytest.raises((RedisError, TypeError)):
        _store(source, **write_kwargs)["k"] = value
    assert source.get("k") == b"old" and source.ttl("k") > 90


@pytest.mark.parametrize("value", ["text", ["a", "b"]])
@pytest.mark.parametrize("write_kwargs", [dict(pxat=2**63 - 1), dict(ex=2**53)])
def test_an_expiry_may_be_very_far(source, value, write_kwargs):
    _store(source, **write_kwargs)["k"] = value
    assert source.pttl("k") > 2**62


@pytest.mark.parametrize("value", ["text", ["a", "b"]])
def test_a_moment_is_to_the_millisecond(source, value):
    moment = datetime.fromtimestamp(SOON + 1000.25, timezone.utc)
    _store(source, pxat=moment)["k"] = value
    assert source.pexpiretime("k") == (SOON + 1000) * 1000 + 250


@pytest.fixture
def after_the_first_pttl(monkeypatch):
    """Call what is put in this list once the store has looked at the old expiry."""
    calls, pttl = [], Pipeline.pttl

    def pttl_then_calls(self, name):
        result = pttl(self, name)
        while calls:
            calls.pop()()
        return result

    monkeypatch.setattr(Pipeline, "pttl", pttl_then_calls)
    return calls


def test_a_key_made_meanwhile_is_not_replaced_with_nx(source, after_the_first_pttl):
    after_the_first_pttl.append(lambda: source.set("k", "other"))
    _store(source, nx=True)["k"] = ["a"]
    assert source.get("k") == b"other"


def test_an_expiry_changed_meanwhile_is_the_one_kept(source, after_the_first_pttl):
    source.set("k", "old", ex=1000)
    after_the_first_pttl.append(lambda: source.expire("k", 100))
    _store(source, keepttl=True)["k"] = ["a"]
    assert 90 < source.ttl("k") <= 100


def test_the_expiry_kept_does_not_drift(source, after_the_first_pttl):
    source.set("k", "old", px=100_000)
    after_the_first_pttl.append(lambda: sleep(0.2))
    _store(source, keepttl=True)["k"] = ["a"]
    assert source.pttl("k") <= 99_800


def test_a_late_answer_does_not_lose_the_expiry(source, monkeypatch):
    source.set("k", "old", px=100_000)
    answers, pttl = [100], Pipeline.pttl

    def late_pttl(self, name):  # the first answer is over by the time it is read
        sleep(0.15 if answers else 0)
        return answers.pop() if answers else pttl(self, name)

    monkeypatch.setattr(Pipeline, "pttl", late_pttl)
    _store(source, keepttl=True)["k"] = ["a"]
    assert 90_000 < source.pttl("k") <= 100_000


def test_a_key_that_expired_meanwhile_leaves_no_expiry(source, after_the_first_pttl):
    source.set("k", "old", px=50)
    after_the_first_pttl.append(lambda: sleep(0.1))
    _store(source, keepttl=True)["k"] = ["a"]
    assert list(_store(source)["k"]) == [b"a"] and source.pttl("k") == -1
