#!/usr/bin/env python3
"""
Assemble an EELS checkout with the ETC material of this repository and run
the EELS tools in it.

The EELS checkout lives in `.eels/` at the commit pinned in `eels.toml`. It
is a scratch directory: every `assemble` first undoes the previous assembly
and then places the material again.

What is placed, and where (paths inside the checkout):

    recipes/<name>/          -> src/ethereum/forks/<name>/ (built, see below)
    framework/<file>.py      -> packages/testing/src/execution_testing/
                                forks/forks/<file>.py
    tests/<dir>/             -> tests/<dir>/
    upstream-tests.toml      -> tests/etc_upstream/... (copied and rewritten)
    framework/etc_json_loader.py
                             -> tests/etc_json_loader.py (see validate)
    framework/etc_conftest.py
                             -> tests/conftest.py (pytest fixtures)

The package `tools/ommers/` is not placed: `ommers` runs it from this
repository in the environment of the checkout. It writes the fixtures of
the ommer tests, which `fill` cannot build, into the output directory of
`fill`. The tests are in `tests/eth_frontier/ommers/`, placed with the
other tests.

The package `tools/difficulty/` is run the same way by `difficulty`. It
writes the difficulty fixtures, from the values in
`tests/eth_frontier/difficulty/`, placed with the other tests.

Two upstream files get one appended import line each, so the test framework
sees the ETC fork and transition classes (see FRAMEWORK_HOOKS).

The fork packages are not stored in this repository. Each is built from a
recipe by the alignment library (`eels_align/`), from the fork packages of
the checkout. The build fails if a built package differs in code from the
lock of its recipe (`recipes/<name>/eels.lock`), and the assembly fails if
the tests of an entry of `upstream-tests.toml` differ from
`upstream-tests.lock`; `lock` writes the locks again, after a change to a
recipe, to `upstream-tests.toml` or to the EELS commit has been reviewed.
`assemble --keep-going` goes on past a failing step and reports every one,
for an update of the EELS commit. A package that differs from its lock in
documentation or comments alone is a warning, and `assemble --strict`, which
CI runs, makes it an error.

By default framework files and own tests are symlinked, so edits made while
working land in this repository. `--copy` copies them instead (CI).

The work is done by the package `tools/etc_assembly/` (see its `__init__`
for the modules). This file is only the entry point.

Usage:
    tools/etc.py fetch
    tools/etc.py assemble [--copy] [--keep-going] [--strict]
    tools/etc.py fill [--copy] [fill arguments...]   (adds --chain-id 61)
    tools/etc.py run [--copy] <command> [arguments...]
    tools/etc.py validate [--copy] <fixtures directory> [pytest arguments...]
    tools/etc.py ommers [--copy] --output DIR [--from FORK] [--until FORK]
                                                    (adds --chain-id 61)
    tools/etc.py difficulty [--copy] --output DIR [--check]
    tools/etc.py package [--output DIR] <fixtures directory>
    tools/etc.py shards [--tests-per-shard N] <collected tests>
    tools/etc.py merge [--copy] --output DIR <shard directory...>
    tools/etc.py lock
    tools/etc.py clean
"""

import sys

from etc_assembly.cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], __doc__.split("\n\n")[0]))
