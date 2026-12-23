# About this build

This documentation was built on **2026-12-23 15:47 UTC** from commit c955d53 on branch master, for **redisdol 0.0.10** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.10) is behind the latest release on PyPI (0.0.11): `pip install redisdol` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | c955d53a2d459f3b97a35909fb9bd01b25fe617d |
| Branch              | master                                   |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/redisdol       |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/redisdol                                                               |
| Run          | 51372738504                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | c955d53a2d459f3b97a35909fb9bd01b25fe617d (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.28  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                             |
|---------------|-----------------------------|
| theme         | auto (Sphinx theme shibuya) |
| accent        | #894200                     |
| api_generator | autosummary                 |
| ignore        | tests/, scrap/, examples/   |
| agent_outputs | true                        |
| aggregates    | md                          |
| ai_artifacts  | true                        |

## Package on PyPI

Latest release: 0.0.11, newer than the documented version (0.0.10).

## Reproduce

```bash
git clone https://github.com/i2mint/redisdol && cd redisdol
git checkout c955d53a2d459f3b97a35909fb9bd01b25fe617d
pip install "epythet==0.2.28"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
