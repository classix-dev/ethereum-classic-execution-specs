"""
Pytest plugin for the shards of the release fill: `--shard I/N` keeps the
tests of shard I of N and deselects the others.

The shards are chosen by `etc_assembly.shards.assign` from the tests that
the fill collects: the tests of one test function for one fork go to the
same shard (see that module). Load the plugin with
`-p fill_shard`, with `tools/` in `PYTHONPATH`, as the workflow does.
"""

from __future__ import annotations

import pytest
from etc_assembly.shards import assign, parse_shard, shard_key


def pytest_addoption(parser: pytest.Parser) -> None:
    """Add `--shard`."""
    parser.addoption(
        "--shard",
        type=parse_shard,
        default=None,
        metavar="I/N",
        help="keep only the tests of shard I of N",
    )


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    """Deselect the tests of the other shards."""
    shard = config.getoption("shard")
    if shard is None:
        return
    number, count = shard
    shards = assign((item.nodeid for item in items), count)
    keep, other = [], []
    for item in items:
        if shards[shard_key(item.nodeid)] == number:
            keep.append(item)
        else:
            other.append(item)
    if other:
        config.hook.pytest_deselected(items=other)
    items[:] = keep
