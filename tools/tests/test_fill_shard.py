"""The pytest plugin that keeps the tests of one shard of the release fill."""

from types import SimpleNamespace
from typing import Any, cast

import fill_shard
import pytest
from etc_assembly.shards import assign, shard_key

TESTS = [
    f"tests/x/test_a.py::test_{name}[fork_{fork}-{form}]"
    for name in "abcdef"
    for fork in ("Phoenix", "Thanos")
    for form in ("state_test", "blockchain_test_from_state_test")
]


class Config:
    """The parts of a pytest configuration that the plugin uses."""

    def __init__(self, shard: tuple[int, int] | None) -> None:
        self.shard = shard
        self.deselected: list[Any] = []
        self.hook = SimpleNamespace(pytest_deselected=self._deselected)

    def getoption(self, name: str) -> tuple[int, int] | None:
        """Return the value of `--shard`."""
        assert name == "shard"
        return self.shard

    def _deselected(self, items: list[Any]) -> None:
        self.deselected.extend(items)


def collect(shard: tuple[int, int] | None) -> tuple[list[str], list[str]]:
    """Return the tests the plugin keeps and those it deselects."""
    config = Config(shard)
    items = [SimpleNamespace(nodeid=test) for test in TESTS]
    fill_shard.pytest_collection_modifyitems(
        cast(pytest.Config, config), cast(list[pytest.Item], items)
    )
    return (
        [item.nodeid for item in items],
        [item.nodeid for item in config.deselected],
    )


def test_a_shard_keeps_the_tests_assigned_to_it() -> None:
    """Shard I of N keeps the tests that `assign` gives it, and no other."""
    shards = assign(TESTS, 3)
    kept: list[str] = []
    for number in (1, 2, 3):
        keep, other = collect((number, 3))
        assert keep == [t for t in TESTS if shards[shard_key(t)] == number]
        assert sorted(keep + other) == sorted(TESTS)
        kept += keep
    assert sorted(kept) == sorted(TESTS)


def test_without_a_shard_every_test_is_kept() -> None:
    """Without `--shard`, nothing is deselected."""
    assert collect(None) == (TESTS, [])
