"""The command line of `tools/etc.py`."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from .assemble import assemble
from .checkout import clean, fetch
from .layout import (
    CHAIN_ID,
    DEFAULT,
    JSON_LOADER_PLUGIN,
    AssemblyError,
)
from .package import package
from .shards import (
    TESTS_PER_SHARD,
    github_output,
    merge,
    plan,
    read_tests,
    table,
)

# Commands whose arguments (after an optional leading --copy) are parsed by
# hand and passed on to the program they run.
PASS_THROUGH = ("fill", "run", "validate", "ommers", "difficulty")


def run_in_eels(command: list[str], env: dict[str, str] | None = None) -> int:
    """Run a command in the EELS checkout and return its exit status."""
    return subprocess.run(command, cwd=DEFAULT.eels, env=env).returncode


def with_chain_id(arguments: list[str]) -> list[str]:
    """Add `--chain-id` with the ETC chain identifier unless it is given."""
    for argument in arguments:
        if argument == "--chain-id" or argument.startswith("--chain-id="):
            return arguments
    return ["--chain-id", str(CHAIN_ID), *arguments]


def validate_command(fixtures: str, arguments: list[str]) -> list[str]:
    """
    Return the command that imports the blocks of the blockchain fixtures
    under `fixtures` with the EELS block validator, as the EELS
    `validate-blocks` recipe does, with the plugin of this repository
    (`framework/etc_json_loader.py`) in place of the conftest of the
    validator.
    """
    directory = Path(fixtures).resolve()
    if (directory / "blockchain_tests").is_dir():
        directory = directory / "blockchain_tests"
    return [
        "uv",
        "run",
        "python",
        "-m",
        "pytest",
        "-p",
        f"tests.{JSON_LOADER_PLUGIN}",
        "--noconftest",
        "-c",
        "pyproject.toml",
        "--allow-post-state-hash",
        *arguments,
        str(directory),
    ]


def _run_passed_through(argv: list[str]) -> int:
    command, rest = argv[0], argv[1:]
    copy = bool(rest) and rest[0] == "--copy"
    if copy:
        rest = rest[1:]
    if command in ("run", "validate") and not rest:
        print(f"error: {command} needs arguments", file=sys.stderr)
        return 2
    try:
        assemble(copy)
    except AssemblyError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    root_path = {**os.environ, "PYTHONPATH": str(DEFAULT.root)}
    if command == "fill":
        return run_in_eels(["uv", "run", "fill", *with_chain_id(rest)])
    if command == "ommers":
        return run_in_eels(
            ["uv", "run", "python", "-m", "tools.ommers"]
            + with_chain_id(rest),
            env=root_path,
        )
    if command == "difficulty":
        return run_in_eels(
            ["uv", "run", "python", "-m", "tools.difficulty", *rest],
            env=root_path,
        )
    if command == "validate":
        return run_in_eels(validate_command(rest[0], rest[1:]))
    return run_in_eels(rest)


def _shards(tests: Path, per_shard: int) -> int:
    try:
        with open(tests) as lines:
            collected = read_tests(lines)
    except OSError as error:
        raise AssemblyError(
            f"cannot read {tests}: {error.strerror}"
        ) from error
    sizes = plan(collected, per_shard)
    sys.stdout.write(github_output(sizes))
    sys.stderr.write(table(sizes))
    return 0


def _merge(copy: bool, output: Path, shards: list[Path]) -> int:
    assemble(copy)
    output = output.resolve()
    moved = merge([shard.resolve() for shard in shards], output)
    print(f"Moved {moved} files from {len(shards)} shards to {output}")
    return run_in_eels(
        ["uv", "run", "genindex", "--input", str(output), "--force", "--quiet"]
    )


def build_parser(description: str = "") -> argparse.ArgumentParser:
    """
    Return the parser of the commands that are not passed through
    (`PASS_THROUGH`).
    """
    parser = argparse.ArgumentParser(
        description=description,
        epilog="fill [--copy] ARGS...: assemble, then run `uv run fill ARGS` "
        "in .eels/ (adds --chain-id 61 unless given). run [--copy] CMD...: "
        "assemble, then run CMD in .eels/. validate [--copy] FIXTURES "
        "[ARGS...]: assemble, then import the blocks of the blockchain "
        "fixtures under FIXTURES with the EELS block validator. ommers "
        "[--copy] ARGS...: assemble, then write the fixtures of the ommer "
        "tests (tests/eth_frontier/ommers/) with `python -m tools.ommers "
        "ARGS` in .eels/ (adds --chain-id 61 unless given). difficulty "
        "[--copy] ARGS...: assemble, then write the difficulty fixtures "
        "(tests/eth_frontier/difficulty/) with `python -m tools.difficulty "
        "ARGS` in .eels/.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("fetch", help="check out the pinned EELS commit in .eels/")
    p = sub.add_parser("assemble", help="place the ETC material in .eels/")
    p.add_argument(
        "--copy",
        action="store_true",
        help="copy instead of symlinking (used by CI)",
    )
    p.add_argument(
        "--keep-going",
        action="store_true",
        help="place everything that can be placed, then fail with every "
        "step that failed (for an update of EELS)",
    )
    p.add_argument(
        "--strict",
        action="store_true",
        help="fail also when a fork package differs from its lock in "
        "documentation or comments alone, which is otherwise a warning "
        "(used by CI)",
    )
    p = sub.add_parser(
        "package",
        help="write fixtures.tar.gz, byte for byte reproducible, "
        "and its checksum, from a fixtures directory",
    )
    p.add_argument(
        "--output",
        type=Path,
        default=Path("."),
        help="directory for the two files (default: the current directory)",
    )
    p.add_argument("fixtures", type=Path, help="the fixtures directory")
    p = sub.add_parser(
        "shards",
        help="plan the shards of a fill from the tests it collects, and "
        "write the matrix of the workflow",
    )
    p.add_argument(
        "--tests-per-shard",
        type=int,
        default=TESTS_PER_SHARD,
        help="tests of one shard on average, which sets the number of "
        f"shards (default: {TESTS_PER_SHARD})",
    )
    p.add_argument(
        "tests",
        type=Path,
        help="the output of `fill --collect-only -q` for the whole fill",
    )
    p = sub.add_parser(
        "merge",
        help="assemble, move the fixtures of the shards into one directory, "
        "and write its index with the EELS `genindex`",
    )
    p.add_argument(
        "--copy",
        action="store_true",
        help="copy instead of symlinking (used by CI)",
    )
    p.add_argument(
        "--output",
        type=Path,
        required=True,
        help="the directory of the merged fixtures",
    )
    p.add_argument(
        "shards",
        type=Path,
        nargs="+",
        help="fixture directories to merge, each with .meta/index.json (the "
        "shards, and the ommer fixtures in CI)",
    )
    sub.add_parser(
        "lock",
        help="assemble, and write the locks of the recipes from the built "
        "fork packages and the lock of the upstream tests",
    )
    sub.add_parser(
        "clean", help="undo the assembly and discard edits in .eels/"
    )
    return parser


def main(argv: list[str], description: str = "") -> int:
    """Run the command line."""
    if argv and argv[0] in PASS_THROUGH:
        return _run_passed_through(argv)
    options = build_parser(description).parse_args(argv)
    try:
        if options.command == "fetch":
            fetch()
        elif options.command == "clean":
            clean()
        elif options.command == "package":
            for written in package(options.fixtures, options.output):
                print(written)
        elif options.command == "shards":
            return _shards(options.tests, options.tests_per_shard)
        elif options.command == "merge":
            return _merge(options.copy, options.output, options.shards)
        elif options.command == "lock":
            assemble(False, "--write-lock")
        elif options.command == "assemble":
            assemble(
                options.copy,
                keep_going=options.keep_going,
                strict=options.strict,
            )
    except AssemblyError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0
