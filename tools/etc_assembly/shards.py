"""
The split of the release fill into shards, and the merge of their fixtures.

Every shard fills the same range of forks over the same test paths, and
keeps the tests of its share (`tools/fill_shard.py`, a pytest plugin). The
tests of one test function for one fork, a transition fork being a fork of
its own, go to the same shard, chosen by `assign` from the tests that the
fill collects, which every shard collects alike. `fill` writes the
fixtures of one test function and one fork into one file per format, so a
file is written by one shard only, and a state test and the blockchain
test made from it, which share their transition results, are filled
together.

`plan` reads the tests of the whole fill (`fill --collect-only -q`) and
chooses the number of shards from the number of tests a shard should have
on average.

The merge moves the fixtures of every shard into one directory, without
their `.meta/`, and fails if a shard has no index (its fill did not finish)
or if two shards write the same file with different contents.
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import os
import re
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

from .layout import AssemblyError

TESTS_PER_SHARD = 20000
"""Tests of one shard on average, by default (see README.md, Continuous
integration)."""

FORK = re.compile(r"\[(?:.*-)?fork_([A-Za-z0-9]+)[-\]]")


def shard_key(test: str) -> str:
    """
    Return what decides the shard of a test, from its identifier: its file,
    its function and its fork, without the other parameters.
    """
    function = re.split(r"[\[@]", test, maxsplit=1)[0]
    fork = FORK.search(test)
    return f"{function} {fork[1]}" if fork else function


def assign(tests: Iterable[str], count: int) -> dict[str, int]:
    """
    Return the shard, from 1 to `count`, of each key (`shard_key`) of the
    tests. Keys are taken largest first, then in order of key, and each
    goes to the shard with the fewest tests so far, the first of them on a
    tie. The keys of one test function for several forks usually have the
    same size and come one after the other, so they go to different
    shards.
    The result depends on the set of tests only, not on their order.
    """
    sizes = Counter(shard_key(test) for test in tests)
    loads = [(0, number) for number in range(1, count + 1)]
    heapq.heapify(loads)
    shards = {}
    for key, size in sorted(
        sizes.items(), key=lambda item: (-item[1], item[0])
    ):
        load, number = heapq.heappop(loads)
        shards[key] = number
        heapq.heappush(loads, (load + size, number))
    return shards


def parse_shard(value: str) -> tuple[int, int]:
    """
    Read `I/N`, shard I of N. A wrong value raises the error that argparse
    reports with its message.
    """
    number, _, count = value.partition("/")
    if not (number.isdigit() and count.isdigit()):
        raise argparse.ArgumentTypeError(f"{value!r} is not I/N")
    if not 1 <= int(number) <= int(count):
        raise argparse.ArgumentTypeError(
            f"shard {number} is not between 1 and {count}"
        )
    return int(number), int(count)


def read_tests(lines: Iterable[str]) -> list[str]:
    """
    Return the test identifiers among the lines of `fill --collect-only
    -q`, each once, in order.
    """
    found = {
        line.rstrip("\n"): None
        for line in lines
        if line.startswith("tests/") and "::" in line
    }
    return list(found)


def plan(tests: list[str], per_shard: int = TESTS_PER_SHARD) -> list[int]:
    """
    Return the number of tests of each shard, for as many shards as
    `per_shard` tests each need.
    """
    if per_shard < 1:
        raise AssemblyError("a shard must hold at least one test")
    if not tests:
        raise AssemblyError("there is no test to fill")
    count = math.ceil(len(tests) / per_shard)
    shards = assign(tests, count)
    sizes = Counter(shards[shard_key(test)] for test in tests)
    return [sizes[number] for number in range(1, count + 1)]


def github_output(sizes: list[int]) -> str:
    """
    Return the outputs of the planning step of the workflow, from the
    number of tests of each shard.
    """
    count = len(sizes)
    width = len(str(count))
    matrix = [
        {"label": str(number).zfill(width), "shard": f"{number}/{count}"}
        for number in range(1, count + 1)
    ]
    labels = " ".join(entry["label"] for entry in matrix)
    return f"matrix={json.dumps(matrix)}\nlabels={labels}\n"


def table(sizes: list[int]) -> str:
    """Return the shards and their tests as text, for people."""
    count = len(sizes)
    lines = [f"{count} shards, {sum(sizes)} tests"]
    lines += [
        f"shard {number}/{count}: {tests} tests"
        for number, tests in enumerate(sizes, 1)
    ]
    return "\n".join(lines) + "\n"


def merge(shards: list[Path], output: Path) -> int:
    """
    Move the fixtures of every shard into `output`, without the `.meta/`
    of each, and return the number of files moved. A shard without
    `.meta/index.json` did not finish its fill. A file that two shards
    write must have the same contents in both; the second is left where it
    is.
    """
    for shard in shards:
        if not (shard / ".meta" / "index.json").is_file():
            raise AssemblyError(f"{shard} has no .meta/index.json")
    output.mkdir(parents=True, exist_ok=True)
    moved = 0
    for shard in shards:
        for directory, names, files in os.walk(shard):
            base = Path(directory)
            if base == shard and ".meta" in names:
                names.remove(".meta")
            target = output / base.relative_to(shard)
            target.mkdir(exist_ok=True)
            for name in files:
                source = base / name
                if source.is_symlink():
                    raise AssemblyError(f"{source} is a symbolic link")
                if (target / name).exists():
                    if (target / name).read_bytes() != source.read_bytes():
                        relative = source.relative_to(shard)
                        raise AssemblyError(
                            f"{relative} differs between shards"
                        )
                    continue
                os.replace(source, target / name)
                moved += 1
    return moved
