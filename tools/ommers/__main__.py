"""
Write the ommer fixtures into the output directory of `fill`.

    python -m tools.ommers --output DIR --chain-id ID
                           [--from FORK] [--until FORK]

The forks are Frontier, Homestead and the forks of `etc_forks.py`, in that
order, from `--from` to `--until`; the transitions are those of
`etc_transition.py` to a selected fork. The tests are those of the module
`CASES`, which the assembly places in the EELS checkout. Each test is
written to

    blockchain_tests/for_<fork>/eth_frontier/ommers/cases/<test>.json

where `fill` would write a test of that module, and the index of the
output directory is written again. `tools/etc.py ommers` runs it in the
assembled EELS checkout, with this repository on the module search path.
"""

import argparse
import importlib
import sys
from pathlib import Path

from execution_testing.cli.gen_index import generate_fixtures_index
from execution_testing.client_clis import ExecutionSpecsTransitionTool
from execution_testing.fixtures.file import Fixtures
from execution_testing.forks import Fork, Frontier, Homestead, TransitionFork
from execution_testing.forks.forks import etc_forks, etc_transition

from .chain import Chain, Registry

CASES = "tests.eth_frontier.ommers.cases"
"""Module of the tests, in the EELS checkout."""

SOURCE = "tests/eth_frontier/ommers/cases.py"
"""Path of the tests, used in fixture identifiers."""

OUTPUT = ("eth_frontier", "ommers", "cases")
"""Directories of the fixtures of a fork, as `fill` names those of `SOURCE`."""


def registry() -> Registry:
    """The tests declared in the module `CASES`."""
    tests = getattr(importlib.import_module(CASES), "registry", None)
    if not isinstance(tests, Registry):
        raise SystemExit(f"{CASES} has no Registry named registry")
    return tests


def forks(first: str | None, last: str | None) -> list[Fork]:
    """The forks of Ethereum Classic from `first` to `last`."""
    every: list[Fork] = [Frontier, Homestead]
    every += [getattr(etc_forks, name) for name in etc_forks.__all__]
    names = [fork.name() for fork in every]
    for name in (first, last):
        if name is not None and name not in names:
            raise SystemExit(f"unknown fork {name}; forks: {names}")
    start = names.index(first) if first else 0
    stop = names.index(last) + 1 if last else len(every)
    return every[start:stop]


def transitions(selected: list[Fork]) -> list[TransitionFork]:
    """The transitions of Ethereum Classic to a selected fork."""
    every = [getattr(etc_transition, name) for name in etc_transition.__all__]
    return [t for t in every if t.transitions_to() in selected]


def main(argv: list[str]) -> int:
    """Write the fixtures and the index."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="the fixtures directory, relative to .eels/",
    )
    parser.add_argument(
        "--chain-id",
        required=True,
        type=int,
        help="the chain identifier of the fixtures",
    )
    parser.add_argument(
        "--from", dest="first", help="the first fork (default: Frontier)"
    )
    parser.add_argument(
        "--until",
        dest="last",
        help="the last fork (default: the last one of etc_forks.py)",
    )
    options = parser.parse_args(argv)

    tests = registry()
    selected = forks(options.first, options.last)
    tool = ExecutionSpecsTransitionTool()
    count = 0
    targets: list[Fork | TransitionFork] = [*selected, *transitions(selected)]
    for fork in targets:
        directory = options.output.joinpath(
            "blockchain_tests", f"for_{fork.name().lower()}", *OUTPUT
        )
        for test in tests.tests:
            if not test.applies_to(fork):
                continue
            fixtures = Fixtures(root={})
            for suffix, arguments in test.cases():
                chain = Chain(fork, tool, options.chain_id)
                test.function(chain, **arguments)
                fixture = chain.fixture()
                fixture.fill_info(
                    t8n_version=tool.version(),
                    test_case_description=test.description,
                    fixture_source_url=f"{SOURCE}#L{test.line}",
                    ref_spec=None,
                    _info_metadata=None,
                )
                key = (
                    f"{SOURCE}::{test.name}"
                    f"[fork_{fork.name()}-blockchain_test{suffix}]"
                )
                fixtures[key] = fixture
                count += 1
            directory.mkdir(parents=True, exist_ok=True)
            path = directory / f"{test.name}.json"
            path.unlink(missing_ok=True)
            fixtures.collect_into_file(path)
            path.with_suffix(".lock").unlink(missing_ok=True)
    tool.shutdown()
    generate_fixtures_index(options.output, quiet_mode=True, force_flag=True)
    print(f"Wrote {count} ommer fixtures to {options.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
