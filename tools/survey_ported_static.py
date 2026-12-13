#!/usr/bin/env python3
"""
Survey the upstream `ported_static` tests for Ethereum Classic forks and
write `upstream/ported_static.toml`.

The upstream tests apply from Cancun. The survey fills every test file for
every fork of Ethereum Classic, from Frontier, with the adaptations of
`upstream/ported_static/conftest.py` and `expectations.py`, and records
for each file the first fork from which it passes for that fork and every
later one. A file that does not pass for the last fork is left out, with
its first failure: the failure of its first failing case, in the order of
the test identifiers, so that the reason does not depend on the order in
which the cases ran.

A file that passes for a fork before its start fork, but fails for a fork
between the two, is listed in a comment of the table for review: a
specification error in one fork would show that way.

The survey fills every format of the fixtures, the blockchain format
included: a test that expects an empty coinbase passes as a state test and
fails as a blockchain test, which pays the block reward.

The survey records every case and goes on after a failure, which a normal
`fill` does not. The EELS `Bytecode` keeps the fork of a cost it is
computing before the computation ends, so after a computation that raised,
the next call for the same fork returns a partial value without raising.
The fills load `tools/survey_cost_cache_reset.py`, which resets those
caches after every test that did not pass, so that a case that must fail
cannot pass because of an earlier one in the same worker.

Run it after changing the pinned EELS commit, then review the changes of
the table. The previous table need not match the files of the new commit:
the survey starts from a table that lists every file at the first fork.
It takes a few minutes per fork.

Usage:
    tools/survey_ported_static.py [-n WORKERS] [--only FILE ...]

With `--only`, the survey fills just those test files and replaces their
entries in the table, which has to exist.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

from etc_assembly import adapter, checkout
from etc_assembly.layout import CHAIN_ID, DEFAULT

LAYOUT = DEFAULT
ROOT = LAYOUT.root
EELS = LAYOUT.eels
SOURCE = "tests/ported_static"
SURVEY = "tests/etc_ported_survey"
PLUGIN = "survey_cost_cache_reset"
TABLE = ROOT / "upstream" / "ported_static.toml"
UNSUPPORTED_KEYS = {
    "move_start": "it sets the start fork of one test, and the survey "
    "starts every test file at the first fork to find the start forks of "
    "the table, which the assembly then gives every file",
}
"""
Keys of the suite entry that the survey does not replay, with the reason.
The survey replays the others with the assembly: `drop_bound` and
`unskip` do not depend on the start fork, and a `variable_gate` compares
the fork under test when the test runs.
"""
FORKS = LAYOUT.etc_forks()


def suite_entry() -> dict:
    """Return the entry of upstream-tests.toml for the suite."""
    with open(ROOT / "upstream-tests.toml", "rb") as f:
        suites = tomllib.load(f)["suite"]
    (entry,) = (suite for suite in suites if suite["source"] == SOURCE)
    unsupported = sorted(UNSUPPORTED_KEYS.keys() & entry.keys())
    if unsupported:
        raise RuntimeError(
            f"the entry of {SOURCE} uses {unsupported[0]}, which the survey "
            f"does not replay: {UNSUPPORTED_KEYS[unsupported[0]]}"
        )
    return entry


def build_survey_copy() -> list[str]:
    """
    Copy the suite to SURVEY and adapt it as the assembly adapts it, with
    the steps of `etc_assembly.adapter` and the entry of
    upstream-tests.toml, but with every test file applying from the first
    fork of Ethereum Classic. Return the test files, relative to the copy.
    """
    entry = suite_entry()
    target = EELS / SURVEY
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(
        EELS / SOURCE, target, ignore=shutil.ignore_patterns("__pycache__")
    )
    files = sorted(target.rglob("*.py"))
    tests = sorted(
        path.relative_to(target).as_posix()
        for path in files
        if path.name.startswith("test_")
    )
    # The skips are not applied: `fill` below leaves out the skipped cases.
    adapter.adapt_suite(
        LAYOUT,
        {key: value for key, value in entry.items() if key != "skip"},
        target,
        files,
        SOURCE,
        lowering={"start": dict.fromkeys(tests, FORKS[0])},
    )
    return tests


def skipped_cases() -> set[tuple[str, str, str]]:
    """
    Return the cases of the suite that upstream-tests.toml skips, as
    (test file, test, case).
    """
    with open(ROOT / "upstream-tests.toml", "rb") as f:
        suites = tomllib.load(f)["suite"]
    return {
        (skip["file"], skip["test"], skip["case"])
        for suite in suites
        if suite["source"] == SOURCE
        for skip in suite.get("skip", [])
        if "case" in skip
    }


def is_skipped(
    rel: str, name: str, skipped: set[tuple[str, str, str]]
) -> bool:
    """Return whether the test case `name` of `rel` is a skipped case."""
    test, _, parameters = name.partition("[")
    parts = set(parameters.rstrip("]").split("-"))
    return any(
        rel == file and test == function and case in parts
        for file, function, case in skipped
    )


def fill(
    fork: str,
    workers: str,
    scratch: Path,
    tests: set[str],
    only: list[str] | None = None,
) -> dict[str, str | None]:
    """
    Fill the survey copy for `fork` and return, per test file, None if all
    its cases passed, or the first line of the failure message of its first
    failing case, by test identifier. The cases that upstream-tests.toml
    skips are left out. With `only`, fill just those test files.
    """
    skipped = skipped_cases()
    junit = scratch / f"{fork}.xml"
    path = [str(ROOT / "tools"), os.environ.get("PYTHONPATH", "")]
    result = subprocess.run(
        [
            "uv",
            "run",
            "--no-sync",
            "fill",
            "--chain-id",
            str(CHAIN_ID),
            "--fork",
            fork,
            "-p",
            PLUGIN,
            *([f"{SURVEY}/{rel}" for rel in only] if only else [SURVEY]),
            "--output",
            str(scratch / f"fixtures-{fork}"),
            "--no-html",
            "--clean",
            "-q",
            "-n",
            workers,
            f"--junitxml={junit}",
        ],
        cwd=EELS,
        env={
            **os.environ,
            "PYTHONPATH": os.pathsep.join(filter(None, path)),
        },
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if not junit.is_file():
        raise SystemExit(
            f"fill for {fork} wrote no report (exit status "
            f"{result.returncode})"
        )
    results: dict[str, str | None] = {}
    failures: dict[str, list[tuple[str, str]]] = defaultdict(list)
    prefix = SURVEY.replace("/", ".") + "."
    for case in ET.parse(junit).getroot().iter("testcase"):
        classname = case.get("classname", "")
        if not classname.startswith(prefix):
            continue
        # The class name ends with the test class, if any.
        parts = classname.removeprefix(prefix).split(".")
        candidates = [
            "/".join(parts[:k]) + ".py" for k in range(len(parts), 0, -1)
        ]
        rel = next((c for c in candidates if c in tests), None)
        if rel is None or is_skipped(rel, case.get("name", ""), skipped):
            continue
        failure = case.find("failure")
        if failure is None:
            failure = case.find("error")
        skipped_case = case.find("skipped")
        if failure is None and skipped_case is None:
            results.setdefault(rel, None)
            continue
        if failure is None:
            # A skip that upstream-tests.toml does not list is no pass.
            assert skipped_case is not None
            failure = skipped_case
            reason = "skipped: " + (skipped_case.get("message") or "")
            message = reason.splitlines()
        else:
            message = (failure.get("message") or "").splitlines()
        failures[rel].append(
            (
                f"{classname}::{case.get('name', '')}",
                (message[0] if message else "failed")[:160],
            )
        )
    for rel, found in failures.items():
        results[rel] = min(found)[1]
    return results


def seed_table() -> None:
    """
    Write a table that starts every test file of the suite at the first
    fork, so that the assembly accepts it whatever files the pinned EELS
    commit has. The survey replaces it at the end.
    """
    checkout.fetch()
    tests = sorted(
        path.relative_to(EELS / SOURCE).as_posix()
        for path in (EELS / SOURCE).rglob("test_*.py")
    )
    TABLE.write_text(
        "[start]\n" + "".join(f'"{rel}" = "{FORKS[0]}"\n' for rel in tests)
    )


def survey(workers: str, only: list[str] | None = None) -> None:
    """
    Run the survey and write the table. With `only`, survey just those
    test files, named as in the table, and keep the entries of the others.
    """
    if only is None:
        seed_table()
    subprocess.run(
        [sys.executable, str(ROOT / "tools/etc.py"), "assemble", "--copy"],
        check=True,
    )
    tests = build_survey_copy()
    if only is not None:
        unknown = sorted(set(only) - set(tests))
        if unknown:
            raise SystemExit(f"not test files of the suite: {unknown}")
        tests = sorted(only)
    passed: dict[str, list[bool]] = defaultdict(list)
    first_failure: dict[str, str] = {}
    with tempfile.TemporaryDirectory() as scratch:
        for fork in FORKS:
            print(f"Filling {fork}", file=sys.stderr)
            results = fill(fork, workers, Path(scratch), set(tests), only)
            for rel in tests:
                ok = rel in results and results[rel] is None
                passed[rel].append(ok)
                if fork == FORKS[-1] and not ok:
                    first_failure[rel] = results.get(rel) or "not collected"
    shutil.rmtree(EELS / SURVEY, ignore_errors=True)

    start: dict[str, str] = {}
    left_out: dict[str, str] = {}
    review: list[str] = []
    for rel in tests:
        row = passed[rel]
        if not row[-1]:
            left_out[rel] = first_failure[rel]
            continue
        index = len(row) - 1
        while index > 0 and row[index - 1]:
            index -= 1
        start[rel] = FORKS[index]
        if any(row[:index]):
            earlier = [FORKS[i] for i in range(index) if row[i]]
            review.append(
                f"{rel}: starts at {FORKS[index]}, "
                f"passes for {', '.join(earlier)}"
            )

    if only is not None:
        start, left_out, review = _merge(tests, start, left_out, review)

    with open(ROOT / "eels.toml", "rb") as f:
        commit = tomllib.load(f)["eels"]["commit"]
    lines = [
        "# Forks of Ethereum Classic for the upstream ported_static tests.",
        "#",
        "# Generated by tools/survey_ported_static.py for EELS commit",
        f"# {commit}.",
        "# Each file of `start` is filled from that fork on; each file of",
        "# `left_out` is not filled, and the reason is its first failure for",
        "# the last fork.",
    ]
    if review:
        lines += ["#", "# Files that pass for a fork before their start fork:"]
        lines += [f"#   {entry}" for entry in review]
    lines += ["", "[start]"]
    lines += [f'"{rel}" = "{fork}"' for rel, fork in sorted(start.items())]
    lines += ["", "[left_out]"]
    lines += [
        f'"{rel}" = {_toml_string(reason)}'
        for rel, reason in sorted(left_out.items())
    ]
    TABLE.write_text("\n".join(lines) + "\n")
    counts: dict[str, int] = defaultdict(int)
    for fork in start.values():
        counts[fork] += 1
    print(
        f"{len(start)} files started, {len(left_out)} left out, "
        f"{len(review)} to review"
    )
    for fork in FORKS:
        print(f"    {fork}: {counts[fork]}")


def _merge(
    surveyed: list[str],
    start: dict[str, str],
    left_out: dict[str, str],
    review: list[str],
) -> tuple[dict[str, str], dict[str, str], list[str]]:
    """
    Return the table with the entries of `surveyed` replaced by the new
    ones, and the lines of the table to review for the other files kept.
    """
    old = tomllib.loads(TABLE.read_text())
    others = set(old["start"]) | set(old["left_out"])
    others -= set(surveyed)
    kept = [
        line[len("#   ") :]
        for line in TABLE.read_text().splitlines()
        if line.startswith("#   ")
        and line[len("#   ") :].partition(":")[0] in others
    ]
    return (
        {k: v for k, v in old["start"].items() if k in others} | start,
        {k: v for k, v in old["left_out"].items() if k in others} | left_out,
        sorted(kept + review),
    )


def _toml_string(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main(argv: list[str]) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "-n",
        dest="workers",
        default="auto",
        help="the pytest-xdist workers of each fill (default: auto)",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        metavar="FILE",
        help="survey only these test files, named as in the table",
    )
    options = parser.parse_args(argv)
    survey(options.workers, options.only)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
