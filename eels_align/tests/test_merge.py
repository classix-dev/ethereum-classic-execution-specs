"""
The three-way merge of lines: changes next to changes of `ours`, and
properties checked on generated line lists with a fixed seed.
"""

import random

import pytest

from eels_align.errors import AlignError
from eels_align.merge import merge

BASE = ["def f():\n", "    check()\n", "    return 1\n"]


def test_insertion_that_ours_has_in_a_replacement() -> None:
    """
    `ours` replaced a line with the lines `theirs` inserts before it and
    another: the insertion is applied already.
    """
    ours = ["def f():\n", "    check()\n", "    charge()\n", "    return 2\n"]
    theirs = [
        "def f():\n",
        "    check()\n",
        "    charge()\n",
        "    return 1\n",
    ]
    assert merge(BASE, ours, theirs) == ours
    after = ["def f():\n", "    check()\n", "    return 1\n", "    done()\n"]
    ours = ["def f():\n", "    check()\n", "    return 2\n", "    done()\n"]
    assert merge(BASE, ours, after) == ours


def test_insertion_next_to_changes_of_ours() -> None:
    """
    An insertion next to lines `ours` replaced or removed goes on its side
    of them, unless `ours` has one of its lines there, or it is inside
    them, or at an insertion of `ours`.
    """
    base = ["a\n", "b\n", "c\n", "d\n"]
    ours = ["a\n", "B\n", "c\n", "d\n"]
    assert merge(base, ours, ["a\n", "x\n", "b\n", "c\n", "d\n"]) == [
        "a\n",
        "x\n",
        "B\n",
        "c\n",
        "d\n",
    ]
    assert merge(
        base, ["a\n", "c\n", "d\n"], ["a\n", "b\n", "x\n", "c\n", "d\n"]
    ) == [
        "a\n",
        "x\n",
        "c\n",
        "d\n",
    ]
    with pytest.raises(AlignError, match="lines of ours that have it"):
        merge(
            base,
            ["a\n", "x\n", "B\n", "c\n", "d\n"],
            [*base[:1], "y\n", "x\n", *base[1:]],
        )
    with pytest.raises(AlignError, match="into lines that ours changed"):
        merge(base, ["a\n", "X\n", "d\n"], ["a\n", "b\n", "x\n", "c\n", "d\n"])
    with pytest.raises(AlignError, match="different lines at the same place"):
        merge(
            base,
            ["a\n", "y\n", "b\n", "c\n", "d\n"],
            ["a\n", "x\n", "b\n", "c\n", "d\n"],
        )


def test_line_added_twice_at_places_that_do_not_touch() -> None:
    """A line that both add, at different places, is a conflict."""
    base = ["a\n", "b\n", "c\n"]
    with pytest.raises(AlignError, match="would be there twice: x"):
        merge(base, ["x\n", "a\n", "b\n", "c\n"], ["a\n", "b\n", "x\n", "c\n"])


POOL = ["x\n", "y\n", "z\n"]


def _edit(base: list[str], center: int, rng: random.Random) -> list[str]:
    """Return `base` with one change made at or next to `center`."""
    start = rng.randint(max(0, center - 1), min(len(base), center + 1))
    kind = rng.choice(["insert", "replace", "delete"])
    if kind != "insert" and start == len(base):
        kind = "insert"
    size = 0 if kind == "insert" else rng.randint(1, min(2, len(base) - start))
    lines = [] if kind == "delete" else rng.choices(POOL, k=rng.randint(1, 2))
    return base[:start] + lines + base[start + size :]


def _cases(count: int) -> list[tuple[list[str], list[str], list[str]]]:
    """Base, ours and theirs, each fork with one or two nearby changes."""
    rng = random.Random(20261216)
    cases = []
    for _ in range(count):
        base = [f"b{i}\n" for i in range(rng.randint(1, 6))]
        center = rng.randint(0, len(base))
        forks = []
        for _ in range(2):
            fork = _edit(base, center, rng)
            if rng.random() < 0.3:
                # A second change, on lines of the base still in the fork.
                kept = [i for i, line in enumerate(fork) if line in base]
                if kept:
                    at = rng.choice(kept)
                    fork = fork[:at] + [rng.choice(POOL)] + fork[at + 1 :]
            forks.append(fork)
        cases.append((base, forks[0], forks[1]))
    return cases


CASES = _cases(4000)


def test_generated_one_side_unchanged() -> None:
    """
    `ours` equal to the base gives `theirs`, `ours` equal to `theirs`
    gives `theirs`, and `theirs` equal to the base fails by design: an
    adopt between two forks that do not differ names nothing.
    """
    for base, ours, theirs in CASES:
        if theirs == base:
            continue
        assert merge(base, base, theirs) == theirs, (base, theirs)
        assert merge(base, theirs, theirs) == theirs, (base, theirs)
        if ours != base:
            with pytest.raises(AlignError, match="do not differ"):
                merge(base, ours, base)


def test_generated_lines_are_not_added_twice() -> None:
    """
    A line that `theirs` adds is never in the result more times than in
    `ours` or in `theirs`, unless the merge fails.
    """
    merged = 0
    for base, ours, theirs in CASES:
        if theirs == base:
            continue
        try:
            result = merge(base, ours, theirs)
        except AlignError:
            continue
        merged += 1
        for line in set(theirs) - set(base):
            assert result.count(line) <= max(
                ours.count(line), theirs.count(line)
            ), (base, ours, theirs, result)
    # The generator makes merges that succeed, not only conflicts.
    assert merged > len(CASES) // 4
