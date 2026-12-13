"""
The assembly of an EELS checkout with the ETC material of this repository,
behind `tools/etc.py`. Only the Python standard library is used, so the
tool runs before `.eels/` exists.

Modules:

    layout      Paths of this repository and of the checkout, constants,
                the forks the framework defines, and the problems an
                assembly that keeps going records.
    checkout    The checkout of the pinned EELS commit in `.eels/`: fetch,
                undo, clean.
    assemble    Placing the fork packages, framework files and tests.
    suites      Placing the entries of `upstream-tests.toml`, and the lock
                of their tests, `upstream-tests.lock`.
    adapter     The adaptation of reused upstream test files (a package; its
                `__init__` lists the public functions).
    package     The reproducible fixtures tarball.
    shards      The split of the release fill into shards, and the merge of
                their fixtures.
    cli         The command line.
"""
