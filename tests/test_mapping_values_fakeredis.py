"""A mapping is refused as a value; a value codec can store it."""

from collections import UserDict

import pytest
from dol import ValueCodecs
from fakeredis import FakeRedis

from redisdol import RedisPersister, store_from_source


@pytest.mark.parametrize("value", [{"a": 1}, {}, UserDict(a=1)])
def test_a_mapping_is_refused_and_the_stored_value_kept(value):
    store = store_from_source(FakeRedis(), RedisPersister)
    store["k"] = "before"
    with pytest.raises(TypeError, match="mapping"):
        store["k"] = value
    assert store["k"] == b"before"


def test_a_json_codec_stores_a_mapping():
    store = ValueCodecs.json()(store_from_source(FakeRedis(), RedisPersister))
    store["k"] = {"a": 1}
    assert store["k"] == {"a": 1}


def test_the_pairs_of_a_mapping_can_be_stored_as_a_list():
    store = store_from_source(FakeRedis(), RedisPersister)
    store["k"] = [f"{k}={v}" for k, v in {"a": 1}.items()]
    assert list(store["k"]) == [b"a=1"]
