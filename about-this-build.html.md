# About this build

This documentation was built on **2026-12-24 08:21 UTC** from commit 6cd8deb on branch master, for **redisdol 0.0.11** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 6cd8debd267159c843f7d8407876ec34e08022ce |
| Branch              | master                                   |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/redisdol       |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/redisdol                                                               |
| Run          | 51544304128                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 6cd8debd267159c843f7d8407876ec34e08022ce (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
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

Latest release: 0.0.11, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/i2mint/redisdol && cd redisdol
git checkout 6cd8debd267159c843f7d8407876ec34e08022ce
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
