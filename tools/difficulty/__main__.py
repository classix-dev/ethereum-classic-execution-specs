"""
Write the difficulty fixtures, or check that the files of a directory are
the ones this generator writes.

    python -m tools.difficulty --output DIR [--check]

The forks are Frontier, Homestead and the forks of `etc_forks.py`. The
forks with an activation block (`ByBlockNumber`) are scheduled, and each
gets one file,

    difficulty_tests/for_<fork>/difficulty.json

with the vectors for the blocks where it is active on mainnet: from its
activation block (block 1 for the first fork) to the block before the next
one, and for the last fork the next million blocks. A fork that is not
scheduled gets no file and is named in the output. With `--check` nothing is
written: the files are computed again and compared with those of the
directory, and the exit status is 1 on any difference, missing file or
extra file under `difficulty_tests/`.

The expected difficulty of a vector is the value `calculate_block_difficulty`
of the fork package gives; this module does no difficulty arithmetic. The
inputs are the values of `tests/eth_frontier/difficulty/vectors.py`, which
the assembly places in the EELS checkout. `tools/etc.py difficulty` runs
this module in that checkout, with this repository on the module search
path.

The fixtures have no `info` field, so the fixture index of the EELS
framework cannot read them: write them after `fill` and the ommer
fixtures, which write that index, and do not index the directory
afterwards.
"""

import argparse
import importlib
import inspect
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from ethereum_types.numeric import U256, Uint
from execution_testing.forks import Fork, Frontier, Homestead
from execution_testing.forks.forks import etc_forks

from ethereum.fork_criteria import ByBlockNumber, Unscheduled
from ethereum_spec_tools.forks import Hardfork

INPUTS = "tests.eth_frontier.difficulty.vectors"
"""Module of the inputs, in the EELS checkout."""

DIRECTORY = "difficulty_tests"
"""Directory of the fixtures, in the output directory."""

SOURCE = "tests/eth_frontier/difficulty/vectors.py"
"""Path of the inputs, written to the `_info` of every file."""

vectors = importlib.import_module(INPUTS)

OPEN_SPAN = 1_000_000
"""Blocks after the activation of the last fork that its file covers."""

PROBE = (vectors.PARENT_TIMESTAMP, 1, 2**50, False)
"""
Input that tells whether the bomb adds anything at a block: the parent
timestamp, the seconds, the parent difficulty and whether the parent has
ommers. It is far above the minimum difficulty.
"""

Vector = tuple[int, int, int, int, int]
"""Block number, parent timestamp, seconds, parent difficulty, ommers."""


@dataclass
class ScheduledFork:
    """A fork with an activation block, and its specification."""

    name: str
    first: int
    last: int
    module: ModuleType


def specifications() -> dict[str, Hardfork]:
    """The fork packages, by the name of their fork class."""
    return {
        spec.short_name.title().replace("_", ""): spec
        for spec in Hardfork.discover()
    }


def forks() -> list[Fork]:
    """Frontier, Homestead and the forks of Ethereum Classic, in order."""
    every: list[Fork] = [Frontier, Homestead]
    every += [getattr(etc_forks, name) for name in etc_forks.__all__]
    return every


def schedule() -> tuple[list[ScheduledFork], list[str]]:
    """The scheduled forks with their block ranges, and the other forks."""
    specs = specifications()
    activations: list[tuple[str, int, ModuleType]] = []
    unscheduled: list[str] = []
    for fork in forks():
        name = fork.name()
        if name not in specs:
            raise SystemExit(f"no specification package for the fork {name}")
        criteria = specs[name].criteria
        if isinstance(criteria, Unscheduled):
            unscheduled.append(name)
        elif isinstance(criteria, ByBlockNumber):
            module = importlib.import_module(
                f"{specs[name].mod.__name__}.fork"
            )
            activations.append((name, int(criteria.block_number), module))
        else:
            raise SystemExit(
                f"{name} activates by timestamp, which is not supported"
            )
    numbers = [number for _, number, _ in activations]
    if numbers != sorted(set(numbers)):
        raise SystemExit(f"activation blocks are not increasing: {numbers}")
    scheduled = []
    for index, (name, number, module) in enumerate(activations):
        first = max(number, 1)
        if index + 1 < len(activations):
            last = activations[index + 1][1] - 1
        else:
            last = first + OPEN_SPAN
        scheduled.append(ScheduledFork(name, first, last, module))
    return scheduled, unscheduled


def difficulty(
    module: ModuleType,
    number: int,
    parent_timestamp: int,
    seconds: int,
    parent_difficulty: int,
    ommers: int,
) -> int:
    """The difficulty the specification gives for the inputs."""
    function = module.calculate_block_difficulty
    arguments: list[Uint | U256 | bool] = [
        Uint(number),
        U256(parent_timestamp + seconds),
        U256(parent_timestamp),
        Uint(parent_difficulty),
    ]
    if "parent_has_ommers" in inspect.signature(function).parameters:
        arguments.append(ommers != 0)
    return int(function(*arguments))


def inputs(first: int, last: int) -> list[Vector]:
    """
    The vectors of the blocks `first` to `last`, without repetitions, in
    five families (see the README): the grid at the first block, the
    factors at the first block, the last block, the edges of every bomb
    period, and the first block with a wide parent timestamp.
    """
    seen: set[Vector] = set()

    def add(
        number: int, parent_timestamp: int, seconds: int, parent: int
    ) -> None:
        for ommers in (0, 1):
            seen.add((number, parent_timestamp, seconds, parent, ommers))

    for parent in vectors.PARENT_DIFFICULTIES:
        for seconds in vectors.SECONDS:
            add(first, vectors.PARENT_TIMESTAMP, seconds, parent)
    for seconds in vectors.FACTOR_SECONDS:
        add(
            first, vectors.PARENT_TIMESTAMP, seconds, vectors.FACTOR_DIFFICULTY
        )
    for parent in vectors.EDGE_DIFFICULTIES:
        for seconds in vectors.EDGE_SECONDS:
            add(last, vectors.PARENT_TIMESTAMP, seconds, parent)
            add(first, vectors.WIDE_PARENT_TIMESTAMP, seconds, parent)
    period_end = (first // vectors.PERIOD + 1) * vectors.PERIOD
    while period_end - 1 <= last:
        for number in (period_end - 1, period_end):
            if first <= number <= last:
                for seconds in vectors.PERIOD_SECONDS:
                    add(
                        number,
                        vectors.PARENT_TIMESTAMP,
                        seconds,
                        vectors.PERIOD_DIFFICULTY,
                    )
        period_end += vectors.PERIOD
    return sorted(seen)


def name_of(vector: Vector) -> str:
    """The name of a vector, which says its inputs in decimal."""
    number, parent_timestamp, seconds, parent, ommers = vector
    name = f"block{number}-difficulty{parent}-seconds{seconds}-ommers{ommers}"
    if parent_timestamp != vectors.PARENT_TIMESTAMP:
        name += f"-parenttime{parent_timestamp}"
    return name


def fixture_of(vector: Vector, expected: int) -> dict[str, str]:
    """The fixture of a vector, in the format of the difficulty tests."""
    number, parent_timestamp, seconds, parent, ommers = vector
    return {
        "currentBlockNumber": hex(number),
        "currentDifficulty": hex(expected),
        "currentTimestamp": hex(parent_timestamp + seconds),
        "parentDifficulty": hex(parent),
        "parentTimestamp": hex(parent_timestamp),
        "parentUncles": hex(ommers),
    }


def fork_file(fork: ScheduledFork) -> tuple[str, int, int]:
    """The text of the file of a fork, and its vectors and left out inputs."""
    module = fork.module
    minimum = int(module.MINIMUM_DIFFICULTY)
    bomb: dict[int, bool] = {}
    cases: dict[str, dict[str, str]] = {}
    left_out = 0
    probe_parent_timestamp, probe_seconds, probe_parent, _ = PROBE
    reference = difficulty(
        module, 1, probe_parent_timestamp, probe_seconds, probe_parent, 0
    )
    for vector in inputs(fork.first, fork.last):
        number, parent_timestamp, seconds, parent, ommers = vector
        if number not in bomb:
            bomb[number] = (
                difficulty(
                    module,
                    number,
                    probe_parent_timestamp,
                    probe_seconds,
                    probe_parent,
                    0,
                )
                != reference
            )
        # The specification takes the minimum after the bomb. Where the
        # bomb is active and the minimum already applies at block 1, a
        # client that takes the minimum first computes another value, so
        # the vector is left out.
        if bomb[number] and (
            difficulty(module, 1, parent_timestamp, seconds, parent, ommers)
            == minimum
        ):
            left_out += 1
            continue
        expected = difficulty(
            module, number, parent_timestamp, seconds, parent, ommers
        )
        cases[name_of(vector)] = fixture_of(vector, expected)
    document = {
        "difficulty": {
            "_info": {
                "description": (
                    f"Difficulty of blocks {fork.first} to {fork.last} of "
                    f"Ethereum Classic mainnet, where {fork.name} is active."
                ),
                "source": SOURCE,
            },
            fork.name: cases,
        }
    }
    text = json.dumps(document, indent=4, sort_keys=True) + "\n"
    return text, len(cases), left_out


def relative(fork: ScheduledFork) -> str:
    """The path of the file of a fork in the output directory."""
    return f"{DIRECTORY}/for_{fork.name.lower()}/difficulty.json"


def main(argv: list[str]) -> int:
    """Write the files, or check them."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="the fixtures directory, relative to .eels/",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="check that the files of the directory are those the "
        "generator writes, and write nothing",
    )
    options = parser.parse_args(argv)

    scheduled, unscheduled = schedule()
    texts: dict[str, str] = {}
    total = 0
    for fork in scheduled:
        text, count, left_out = fork_file(fork)
        texts[relative(fork)] = text
        total += count
        print(
            f"{fork.name}: blocks {fork.first} to {fork.last}, "
            f"{count} vectors, {left_out} inputs left out",
            file=sys.stderr,
        )
    if unscheduled:
        print(
            f"No file for the forks that are not scheduled: {unscheduled}",
            file=sys.stderr,
        )

    if options.check:
        problems = []
        root = options.output / DIRECTORY
        found = {
            path.relative_to(options.output).as_posix()
            for path in root.rglob("*")
            if path.is_file()
        }
        for path in sorted(found - set(texts)):
            problems.append(f"extra file {path}")
        for path, text in texts.items():
            target = options.output / path
            if path not in found:
                problems.append(f"missing file {path}")
            elif target.read_text() != text:
                problems.append(f"different file {path}")
        for problem in problems:
            print(problem, file=sys.stderr)
        if problems:
            return 1
        print(
            f"{total} difficulty vectors match {options.output}",
            file=sys.stderr,
        )
        return 0

    for path, text in texts.items():
        target = options.output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    print(
        f"Wrote {total} difficulty vectors to {options.output}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
