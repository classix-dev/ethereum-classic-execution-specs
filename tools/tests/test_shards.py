"""The shards of the release fill and the merge of their fixtures."""

import argparse
from pathlib import Path

import pytest
from etc_assembly.layout import AssemblyError
from etc_assembly.shards import (
    assign,
    github_output,
    merge,
    parse_shard,
    plan,
    read_tests,
    shard_key,
    table,
)

FILE = "tests/x/test_a.py"


def node(function: str, fork: str, rest: str = "state_test") -> str:
    """Return the identifier of a filled test."""
    return f"{FILE}::{function}[fork_{fork}-{rest}]"


def test_key_is_file_function_and_fork() -> None:
    """Other parameters, and the group xdist adds, do not count."""
    assert shard_key(node("test_f", "Spiral")) == f"{FILE}::test_f Spiral"
    assert shard_key(
        node("test_f", "Spiral", "blockchain_test_from_state_test-case 1")
        + "@t8n-cache-1234"
    ) == shard_key(node("test_f", "Spiral"))
    assert shard_key(node("test_f", "MystiqueToSpiralAt5")) == (
        f"{FILE}::test_f MystiqueToSpiralAt5"
    )
    assert shard_key(f"{FILE}::test_g") == f"{FILE}::test_g"


def test_assign_keeps_a_function_and_fork_together() -> None:
    """Both formats of a case, and all its cases, are in one shard."""
    tests = [
        node(f"test_{name}", fork, f"{form}-case_{case}")
        for name in "abcdefg"
        for fork in ("Phoenix", "Thanos", "Magneto")
        for form in ("state_test", "blockchain_test_from_state_test")
        for case in range(3)
    ]
    shards = assign(tests, 4)
    assert set(shards.values()) == {1, 2, 3, 4}
    assert len(shards) == 7 * 3
    assert assign(reversed(tests), 4) == shards


def test_assign_spreads_the_forks_of_a_function() -> None:
    """Keys of the same size go to the shards with the fewest tests."""
    tests = [
        node("test_big", fork, f"case_{n}")
        for fork in "ABCD"
        for n in range(9)
    ]
    tests += [node("test_small", "A", f"case_{n}") for n in range(2)]
    shards = assign(tests, 4)
    assert sorted(shards[f"{FILE}::test_big {fork}"] for fork in "ABCD") == [
        1,
        2,
        3,
        4,
    ]
    assert shards[f"{FILE}::test_small A"] == 1


def test_plan_counts_every_test_once() -> None:
    """The number of shards follows the tests per shard."""
    tests = [node(f"test_{n}", "Spiral") for n in range(10)]
    assert plan(tests, 3) == [3, 3, 2, 2]
    assert plan(tests, 10) == [10]
    with pytest.raises(AssemblyError, match="no test to fill"):
        plan([], 3)
    with pytest.raises(AssemblyError, match="at least one test"):
        plan(tests, 0)


def test_read_tests_skips_other_lines() -> None:
    """Only test identifiers are read, each once."""
    lines = [
        "tests/x/test_a.py::test_f[fork_A-state_test-a b]\n",
        " pytest-regex selected 3 tests\n",
        "tests/x/test_a.py::test_f[fork_A-state_test-a b]\n",
        "\n",
        "3/3 tests collected in 0.1s\n",
    ]
    assert read_tests(lines) == [
        "tests/x/test_a.py::test_f[fork_A-state_test-a b]"
    ]


def test_parse_shard() -> None:
    """A shard is I/N with I from 1 to N."""
    assert parse_shard("3/12") == (3, 12)
    for wrong in ("0/2", "3/2", "a/2", "2"):
        with pytest.raises(argparse.ArgumentTypeError):
            parse_shard(wrong)


def test_github_output() -> None:
    """The matrix names each shard and the count."""
    assert github_output([5, 5]) == (
        'matrix=[{"label": "1", "shard": "1/2"}, '
        '{"label": "2", "shard": "2/2"}]\nlabels=1 2\n'
    )
    assert github_output([1] * 10).split("\n")[1].startswith("labels=01 02")


def test_table() -> None:
    """The table gives the tests of every shard and their sum."""
    assert table([3, 2]) == (
        "2 shards, 5 tests\nshard 1/2: 3 tests\nshard 2/2: 2 tests\n"
    )


def shard(root: Path, files: dict[str, str]) -> Path:
    """Write the fixtures of a shard, with its index."""
    (root / ".meta").mkdir(parents=True)
    (root / ".meta" / "index.json").write_text("{}")
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    return root


def test_merge(tmp_path: Path) -> None:
    """Files are moved once, without the `.meta/` of the shards."""
    one = shard(tmp_path / "one", {"state_tests/a.json": "1", "x.json": "s"})
    two = shard(tmp_path / "two", {"state_tests/b.json": "2", "x.json": "s"})
    output = tmp_path / "out"
    assert merge([one, two], output) == 3
    found = sorted(p.relative_to(output).as_posix() for p in output.rglob("*"))
    assert found == [
        "state_tests",
        "state_tests/a.json",
        "state_tests/b.json",
        "x.json",
    ]


def test_merge_fails_on_a_difference_or_a_missing_index(
    tmp_path: Path,
) -> None:
    """A file written twice differently, or an unfinished shard, fails."""
    one = shard(tmp_path / "one", {"a.json": "1"})
    two = shard(tmp_path / "two", {"a.json": "2"})
    with pytest.raises(AssemblyError, match="a.json differs"):
        merge([one, two], tmp_path / "out")
    (two / ".meta" / "index.json").unlink()
    with pytest.raises(AssemblyError, match="no .meta/index.json"):
        merge([one, two], tmp_path / "out2")


def test_merge_refuses_a_symbolic_link(tmp_path: Path) -> None:
    """A fixture file of a shard that is a symbolic link fails."""
    one = shard(tmp_path / "one", {"a.json": "1"})
    (one / "b.json").symlink_to(one / "a.json")
    with pytest.raises(AssemblyError, match="b.json is a symbolic link"):
        merge([one], tmp_path / "out")
