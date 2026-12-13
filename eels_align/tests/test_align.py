"""
Tests of the alignment library, on a small invented EELS checkout.

Run them in the environment of the EELS checkout:

    cd .eels
    PYTHONPATH=.. uv run pytest -c /dev/null ../eels_align/tests
"""

import subprocess
from pathlib import Path

import pytest

from eels_align import AlignError, Eels, build_package, explain, load
from eels_align.drift import report
from eels_align.eels import FRAMEWORK_EIPS
from eels_align.locate import find
from eels_align.lock import code_digest, source_digest
from eels_align.merge import merge
from eels_align.prune import remove_uses

OLD = '''"""The old fork."""

from typing import Final

from .other import Uint, helper, scale

LIMIT = 10
"""
The limit.
"""
DELAY = Uint(3)


class Ops:
    """Instructions."""

    ADD = 0x01
    OLDOP = 0x02


TABLE: Final = {
    Ops.ADD: helper,
    Ops.OLDOP: scale,
}


def compute(
    number: int,
    extra: int,
) -> int:
    """
    Compute.
    """
    total = number * 2
    # The delay is applied here.
    periods = extra - DELAY
    if periods >= 0:
        total += periods

    # Never below the limit.
    return max(total, LIMIT)
'''

NEW = (
    OLD.replace("The old fork", "The new fork")
    .replace("LIMIT = 10", "LIMIT = 20")
    .replace("    OLDOP = 0x02\n", "    OLDOP = 0x02\n    NEWOP = 0x03\n")
    .replace(
        "    Ops.OLDOP: scale,\n",
        "    Ops.OLDOP: scale,\n    Ops.NEWOP: helper,\n",
    )
    .replace("    total = number * 2\n", "    total = number * 3\n")
)

MODULE = '''"""The package."""
'''

RECIPE = """
package = "classic"
base = "old"
after = "old"
changes = ["EIP-1", "ECIP-2"]

[change.EIP-1]
title = "Take from the new fork"
reason = "A reason."
steps = [
    {{ take = ["LIMIT", "Ops.NEWOP"], from = "new", in = "fork.py" }},
    {{ take = ["TABLE[Ops.NEWOP]"], from = "new", in = "fork.py" }},
    {{ adopt = "compute", between = ["old", "new"], in = "fork.py" }},
]

[change.ECIP-2]
title = "Remove the delay"
reason = "Another reason."
steps = [
    {steps}
]
"""

REMOVE = (
    '{ remove = ["DELAY"], in = "fork.py", uses-in = ["compute"] },\n'
    '    { remove = ["Ops.OLDOP"], in = "fork.py", uses-in = ["TABLE"] },'
)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """Return a directory with an EELS checkout and a recipe."""
    forks = tmp_path / "eels" / "src" / "ethereum" / "forks"
    for name, text in (("old", OLD), ("new", NEW)):
        (forks / name).mkdir(parents=True)
        (forks / name / "fork.py").write_text(text)
        (forks / name / "other.py").write_text('"""Other."""\n')
    (tmp_path / "eels" / "pyproject.toml").write_text(
        "[tool.ruff]\nline-length = 79\n"
    )
    (tmp_path / "recipes" / "classic").mkdir(parents=True)
    (tmp_path / "recipes" / "classic" / "__init__.py").write_text(MODULE)
    return tmp_path


def build(root: Path, steps: str = REMOVE, lock: str = "ignore") -> str:
    """Build the test recipe and return the built `fork.py`."""
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(RECIPE.format(steps=steps))
    build_package(
        load(recipe), Eels(root / "eels"), root, root / "out", lock=lock
    )
    return (root / "out" / "classic" / "fork.py").read_text()


def test_build(root: Path) -> None:
    """The steps take, adopt and remove, and unused imports go."""
    text = build(root)
    assert '"""The classic fork."""' in text
    assert "LIMIT = 20\n" in text
    assert "    NEWOP = 0x03\n" in text and "OLDOP" not in text
    assert "    Ops.NEWOP: helper,\n" in text and "scale" not in text
    assert "    total = number * 3\n    # Never below" in text
    assert "DELAY" not in text and "periods" not in text
    assert "    extra: int,  # noqa: ARG001\n" in text
    other = root / "out" / "classic" / "other.py"
    assert other.read_text() == '"""Other."""\n'


def test_built_package_is_not_an_eels_fork(root: Path) -> None:
    """A package built beside the EELS forks is not read as one of them."""
    forks = root / "eels" / "src" / "ethereum" / "forks"
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(RECIPE.format(steps=REMOVE))
    build_package(load(recipe), Eels(root / "eels"), root, forks)
    assert (forks / "classic" / "fork.py").exists()
    assert Eels(root / "eels").forks == ("new", "old")


def test_upstream_package_is_kept(root: Path) -> None:
    """A package that EELS has under the name of the recipe is kept."""
    forks = root / "eels" / "src" / "ethereum" / "forks"
    (forks / "classic").mkdir()
    (forks / "classic" / "fork.py").write_text(OLD)
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(RECIPE.format(steps=REMOVE))
    with pytest.raises(AlignError, match="not built by eels_align"):
        build_package(load(recipe), Eels(root / "eels"), root, forks)
    assert (forks / "classic" / "fork.py").read_text() == OLD


def test_lock(root: Path) -> None:
    """A locked build fails when EELS changes a file the recipe changes."""
    build(root, lock="write")
    build(root, lock="check")
    fork = root / "eels" / "src" / "ethereum" / "forks" / "old" / "fork.py"
    fork.write_text(OLD.replace("ADD = 0x01", "ADD = 0x11"))
    with pytest.raises(AlignError, match="fork.py: code changed"):
        build(root, lock="check")


def test_lock_covers_every_file(root: Path) -> None:
    """
    The lock covers every file of the package, with its kind: the files
    taken whole, the files added, and the files of the base fork that no
    step names.
    """
    forks = root / "eels" / "src" / "ethereum" / "forks"
    (forks / "new" / "other.py").write_text('"""Other, newer."""\n')
    (forks / "old" / "plain.py").write_text("VALUE = 1\n")
    (root / "own").mkdir()
    (root / "own" / "mine.py").write_text(OWN)
    steps = (
        '{ files = ["other.py"], from = "new" },\n'
        '    { add = "mine.py", own = "own/mine.py" },\n    ' + REMOVE
    )
    build(root, steps, lock="write")
    lock = (root / "recipes" / "classic" / "eels.lock").read_text()
    for name, kind in (
        ("mine.py", "own"),
        ("other.py", "taken"),
        ("plain.py", "inherited"),
        ("fork.py", "changed"),
        ("__init__.py", "own"),
    ):
        assert f'"{name}" = {{ kind = "{kind}", source = ' in lock
    build(root, steps, lock="check")
    (forks / "new" / "other.py").write_text('"""Other."""\nX = 1\n')
    with pytest.raises(AlignError, match="other.py: code changed"):
        build(root, steps, lock="check")
    (forks / "new" / "other.py").write_text('"""Other, newer."""\n')
    (root / "own" / "mine.py").write_text(OWN + "\nEXTRA = 1\n")
    with pytest.raises(AlignError, match="mine.py: code changed"):
        build(root, steps, lock="check")
    (root / "own" / "mine.py").write_text(OWN)
    (forks / "old" / "plain.py").write_text("VALUE = 2\n")
    with pytest.raises(AlignError, match="plain.py: code changed"):
        build(root, steps, lock="check")
    (forks / "old" / "plain.py").unlink()
    with pytest.raises(AlignError, match="plain.py: removed"):
        build(root, steps, lock="check")


def test_lock_warns_on_documentation(root: Path) -> None:
    """
    A change of docstrings or comments alone is a warning, in a file that
    a step changes as in one it does not.
    """
    forks = root / "eels" / "src" / "ethereum" / "forks"
    build(root, lock="write")
    (forks / "old" / "fork.py").write_text(
        OLD.replace('"""Instructions."""', '"""The instructions."""')
    )
    (forks / "old" / "other.py").write_text('"""Other, documented."""\n')
    recipe = load(root / "recipes" / "classic" / "spec.toml")
    built = build_package(
        recipe, Eels(root / "eels"), root, root / "out", lock="check"
    )
    assert built.warnings == [
        f"classic: {name}: documentation or comments changed since "
        "eels.lock was written; write the lock again to record it "
        "(`tools/etc.py lock`)"
        for name in ("fork.py", "other.py")
    ]


def test_strict_lock_fails_on_documentation(root: Path) -> None:
    """
    A strict check, as CI runs it, fails on a change of docstrings or
    comments alone, and names the files.
    """
    forks = root / "eels" / "src" / "ethereum" / "forks"
    build(root, lock="write")
    recipe = load(root / "recipes" / "classic" / "spec.toml")
    build_package(
        recipe, Eels(root / "eels"), root, root / "out", "check", strict=True
    )
    (forks / "old" / "other.py").write_text('"""Other, documented."""\n')
    with pytest.raises(
        AlignError,
        match="other.py: documentation or comments changed",
    ):
        build_package(
            recipe,
            Eels(root / "eels"),
            root,
            root / "out",
            "check",
            strict=True,
        )


def test_code_digest() -> None:
    """
    The code digest leaves out docstrings, string statements and comments,
    and nothing else.
    """
    text = 'def f(x):\n    """Doc."""\n    return x + 1\n'
    same = (
        '"""Module."""\n\n\ndef f(x):  # comment\n'
        '    """Other doc."""\n    "A string statement."\n'
        "    return (x + 1)\n"
    )
    assert code_digest(text) == code_digest(same)
    assert source_digest(text) != source_digest(same)
    for other in (
        text.replace("x + 1", "x + 2"),
        text.replace("x + 1", "x - 1"),
        text.replace("return x + 1", 'return "Doc."'),
        text.replace("def f(x)", "def f(x, y=None)"),
    ):
        assert code_digest(other) != code_digest(text)


SHARED = """from ethereum.base import ROOT

VALUE = ROOT
"""


def test_lock_covers_shared_modules_and_framework_classes(root: Path) -> None:
    """
    The lock covers the modules of src/ethereum outside the fork packages
    that the package imports, through each other too, and the EIP classes
    of the framework that the fork class and its parents use.
    """
    source = root / "eels" / "src" / "ethereum"
    (source / "__init__.py").write_text("")
    (source / "base.py").write_text("from .deep import ROOT\n")
    (source / "deep.py").write_text("ROOT = 1\n")
    (source / "unused.py").write_text("X = 1\n")
    (source / "forks" / "old" / "plain.py").write_text(SHARED)
    eips = root / "eels" / FRAMEWORK_EIPS
    for name in ("one/eip_1.py", "two/eip_2.py", "three/eip_3.py"):
        (eips / name).parent.mkdir(parents=True)
        (eips / name).write_text(f'"""{name}."""\n')
    (root / "framework").mkdir()
    (root / "framework" / "etc_forks.py").write_text(
        "class Earlier(eips.EIP1, Homestead): ...\n"
        "class Classic(eips.EIP2, Earlier): ...\n"
        "class Later(eips.EIP3, Classic): ...\n"
    )
    build(root, lock="write")
    lock = (root / "recipes" / "classic" / "eels.lock").read_text()
    for name in (
        "ethereum/__init__.py",
        "ethereum/base.py",
        "ethereum/deep.py",
        "one/eip_1.py",
        "two/eip_2.py",
    ):
        assert f'"{name}" = {{ source = ' in lock
    assert "unused.py" not in lock and "eip_3.py" not in lock
    (source / "deep.py").write_text("ROOT = 2\n")
    with pytest.raises(AlignError, match="module ethereum/deep.py: code"):
        build(root, lock="check")
    (source / "deep.py").write_text("ROOT = 1\n")
    (eips / "one" / "eip_1.py").write_text("X = 1\n")
    with pytest.raises(AlignError, match="class one/eip_1.py: code"):
        build(root, lock="check")


def test_keep_going(root: Path) -> None:
    """A build that keeps going reports every step that fails."""
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(
        RECIPE.format(
            steps='{ remove = ["MISSING"], in = "fork.py" },\n'
            '    { remove = ["ABSENT"], in = "fork.py" },'
        )
    )
    with pytest.raises(AlignError, match="MISSING") as stopped:
        build_package(load(recipe), Eels(root / "eels"), root, root / "out")
    assert "ABSENT" not in str(stopped.value)
    with pytest.raises(AlignError, match="2 steps failed") as kept:
        build_package(
            load(recipe),
            Eels(root / "eels"),
            root,
            root / "out",
            keep_going=True,
        )
    assert "MISSING" in str(kept.value) and "ABSENT" in str(kept.value)


def _git(directory: Path, *arguments: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *arguments],
        cwd=directory,
        check=True,
        capture_output=True,
    )


def test_drift(root: Path) -> None:
    """
    The drift report lists every file of the package that changes between
    two checkouts, a file that no step names included, with the commits
    that change it, and compares a checkout with the locks.
    """
    eels = root / "eels"
    _git(eels, "init", "-q")
    _git(eels, "add", "-A")
    _git(eels, "commit", "-q", "-m", "First")
    _git(eels, "worktree", "add", "-q", "--detach", str(root / "before"))
    forks = eels / "src" / "ethereum" / "forks"
    (forks / "old" / "other.py").write_text('"""Other."""\nX = 1\n')
    _git(eels, "commit", "-q", "-am", "Change other.py")
    (forks / "old" / "fork.py").write_text(
        OLD.replace("Instructions.", "Opcodes.")
    )
    _git(eels, "commit", "-q", "-am", "Document Ops")
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(RECIPE.format(steps=REMOVE))
    text, complete = report(
        [load(recipe)], Eels(eels), root, Eels(root / "before")
    )
    assert complete
    lines = text.splitlines()
    other = lines.index("  other.py: code changed [inherited]")
    assert lines[other + 1].endswith(" Change other.py")
    fork = lines.index(
        "  fork.py: documentation or comments changed [changed]"
    )
    assert lines[fork + 1].endswith(" Document Ops")
    assert "classic (base old): 2 differences" in lines
    build_package(
        load(recipe), Eels(root / "before"), root, root / "out", "write"
    )
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=root / "before",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    (root / "eels.toml").write_text(f'[eels]\ncommit = "{head}"\n')
    assert (
        report([load(recipe)], Eels(eels), root)[0].splitlines()[2:]
        == (lines[2:])
    )


@pytest.mark.parametrize(
    ("steps", "message"),
    [
        ('{ remove = ["DELAY"], in = "fork.py" },', "still uses"),
        (
            '{ remove = ["MISSING"], in = "fork.py" },',
            "MISSING is not defined, imported or used",
        ),
        (
            '{ rename = "DELAY", to = "LIMIT", in = "fork.py", '
            'within = ["TABLE"] },',
            "TABLE does not read DELAY",
        ),
        (
            '{ take = ["LIMIT"], from = "new", in = "fork.py" },',
            "already the same",
        ),
        (
            '{ take = ["compute/absent"], from = "new", in = "fork.py" },',
            "not found",
        ),
        (
            '{ import = ["Final"], module = ".other", in = "other.py" },',
            "neither defined",
        ),
        ('{ files = ["other.py"], from = "new" },', "the same in"),
        ('{ remove-opcode = "ADD", from = "new" },', "unknown keys"),
    ],
)
def test_failures(root: Path, steps: str, message: str) -> None:
    """A step that names something missing, or changes nothing, fails."""
    with pytest.raises(AlignError, match=message):
        build(root, steps)


def test_rename_and_import(root: Path) -> None:
    """A name that a rename makes the file read is imported."""
    text = build(
        root,
        '{ rename = "DELAY", to = "PAUSE", in = "fork.py", '
        'within = ["compute"] },\n'
        '    { import = ["PAUSE"], module = ".mine", in = "fork.py" },',
    )
    assert "    periods = extra - PAUSE\n" in text
    assert "from .mine import PAUSE\n" in text
    assert "DELAY = Uint(3)\n" in text


def test_import_unread_definition(root: Path) -> None:
    """A definition the file no longer reads is imported as a re-export."""
    text = build(
        root,
        '{ import = ["compute", "DELAY"], module = ".mine", in = "fork.py" },',
    )
    assert "def compute" not in text
    assert "from .mine import DELAY as DELAY\n" in text
    assert "from .mine import compute as compute\n" in text


def test_import(root: Path) -> None:
    """A name is imported from another module."""
    text = build(
        root,
        '{ import = ["helper"], module = ".mine", in = "fork.py" },',
    )
    assert "from .mine import helper\nfrom .other import Uint, scale\n" in text


OWN = '''"""A module of the repository."""

LIMIT = 30


def periods_of(extra: int) -> int:
    """Return the periods."""
    return extra - 1


def other_of(missing: int) -> int:
    """Return something else."""
    return missing
'''


def test_own_module(root: Path) -> None:
    """A module of the repository replaces a definition and a formula."""
    (root / "own").mkdir()
    (root / "own" / "mine.py").write_text(OWN)
    text = build(
        root,
        '{ add = "mine.py", own = "own/mine.py" },\n'
        '    { import = ["LIMIT"], module = ".mine", in = "fork.py" },\n'
        '    { compute = "compute/periods", with = "periods_of", '
        'module = ".mine", in = "fork.py" },',
    )
    assert "from .mine import LIMIT, periods_of\n" in text
    assert "LIMIT = " not in text and "The limit." not in text
    assert (
        "    # The delay is applied here.\n    periods = periods_of(extra)\n"
        in text
    )
    assert (root / "out" / "classic" / "mine.py").read_text() == OWN
    with pytest.raises(AlignError, match="takes \\['missing'\\]"):
        build(
            root,
            '{ add = "mine.py", own = "own/mine.py" },\n'
            '    { compute = "compute/periods", with = "other_of", '
            'module = ".mine", in = "fork.py" },',
        )


def test_remove_statement(root: Path) -> None:
    """A statement is removed with its uses in its function."""
    text = build(root, '{ remove = ["compute/periods"], in = "fork.py" },')
    assert "periods" not in text and "DELAY = Uint(3)" in text
    assert "    extra: int,  # noqa: ARG001\n" in text


def test_remove_statement_without_names(root: Path) -> None:
    """A statement that binds no name is removed, with nothing to prune."""
    text = build(root, '{ remove = ["compute/return"], in = "fork.py" },')
    assert "max(total, LIMIT)" not in text and "total += periods" in text


def test_conflict(root: Path) -> None:
    """Adopting a change to lines that already differ fails."""
    forks = root / "eels" / "src" / "ethereum" / "forks"
    recipe = RECIPE.replace('between = ["old"', 'between = ["x"')
    (forks / "x").mkdir()
    (forks / "x" / "fork.py").write_text(OLD.replace("number * 2", "number"))
    (root / "recipes" / "classic" / "spec.toml").write_text(
        recipe.format(steps=REMOVE)
    )
    with pytest.raises(AlignError, match="conflict"):
        build_package(
            load(root / "recipes" / "classic" / "spec.toml"),
            Eels(root / "eels"),
            root,
            root / "out",
        )


def test_merge() -> None:
    """A change is applied next to lines that differ, not onto them."""
    base = ["a\n", "b\n", "c\n"]
    theirs = ["a\n", "new\n", "b\n", "C\n"]
    assert merge(base, ["a\n", "b\n", "c\n", "ours\n"], theirs) == [
        "a\n",
        "new\n",
        "b\n",
        "C\n",
        "ours\n",
    ]
    with pytest.raises(AlignError, match="conflict"):
        merge(base, ["a\n", "b\n", "ours\n"], theirs)
    with pytest.raises(AlignError, match="do not differ"):
        merge(base, base, base)


MERGE_BASE = ["def f():\n", "    check()\n", "    x = 1\n", "    return x\n"]
MERGE_THEIRS = [
    "def f():\n",
    "    check()\n",
    "    charge()\n",
    "    x = 2\n",
    "    return x\n",
]


def test_merge_with_one_side_unchanged() -> None:
    """
    Ours equal to the base gives theirs, and ours equal to theirs gives
    theirs: a change that ours already made is not made twice.
    """
    assert merge(MERGE_BASE, MERGE_BASE, MERGE_THEIRS) == MERGE_THEIRS
    assert merge(MERGE_BASE, MERGE_THEIRS, MERGE_THEIRS) == MERGE_THEIRS
    removed = MERGE_BASE[:1] + MERGE_BASE[2:]
    assert merge(MERGE_BASE, MERGE_BASE, removed) == removed
    assert merge(MERGE_BASE, removed, removed) == removed


def test_merge_coincident_insertion() -> None:
    """An insertion that ours has at the same place is not repeated."""
    base = ["def f():\n", "    check()\n", "    return 1\n"]
    ours = ["def f():\n", "    check()\n", "    charge()\n", "    return 1\n"]
    theirs = ["def g():\n", *ours[1:]]
    assert merge(base, ours, theirs) == theirs


def test_merge_conflicts() -> None:
    """
    Different insertions at the same place, and a removal of a line that
    ours changed, are conflicts.
    """
    base = ["a\n", "b\n", "c\n"]
    with pytest.raises(AlignError, match="different lines at the same"):
        merge(base, ["a\n", "x\n", "b\n", "c\n"], ["a\n", "y\n", "b\n", "c\n"])
    with pytest.raises(AlignError, match="a removed line is changed: b"):
        merge(base, ["a\n", "B\n", "c\n"], ["a\n", "c\n"])


def test_merge_overlapping_removals() -> None:
    """
    A removal of lines that ours removed in part removes the rest, and
    one that ours removed whole changes nothing.
    """
    base = ["a\n", "b\n", "c\n", "d\n", "e\n"]
    ours = ["a\n", "d\n", "e\n"]
    assert merge(base, ours, ["a\n", "b\n", "e\n"]) == ["a\n", "e\n"]
    assert merge(base, ours, ["a\n", "c\n", "d\n", "e\n"]) == ours
    assert merge(base, ours, ["a\n", "b\n", "c\n", "d\n"]) == ["a\n", "d\n"]


def test_addresses() -> None:
    """Addresses resolve to whole lines."""
    lines = OLD.splitlines()

    def text(address: str) -> list[str]:
        part = find(OLD, address, "old").part
        assert part is not None
        return lines[part.start : part.end]

    assert text("LIMIT") == ["LIMIT = 10", '"""', "The limit.", '"""']
    assert text("Ops.ADD") == ["    ADD = 0x01"]
    assert text("TABLE[Ops.OLDOP]") == ["    Ops.OLDOP: scale,"]
    assert text("compute/periods")[0] == "    # The delay is applied here."
    assert text("compute/return")[-1] == "    return max(total, LIMIT)"
    assert find(OLD, "compute/if#2", "old").part is None
    with pytest.raises(AlignError, match="invalid address"):
        find(OLD, "compute()", "old")


ENDING = '''"""A fork."""


def first() -> int:
    return 1


def revert() -> int:
    """Revert."""
    return {value}

    # PROGRAM COUNTER
    # no-op


# The banner of the next function.
def last() -> int:
    return 3


class Holder:
    def member(self) -> int:
        return 4

        # the end of the member

    # belongs to the next member
    def other(self) -> int:
        return 5
'''


def test_part_ends_with_its_comments() -> None:
    """A function or a member includes the comments that end its body."""
    source = ENDING.format(value=2)
    lines = source.splitlines()

    def text(address: str) -> list[str]:
        part = find(source, address, "old").part
        assert part is not None
        return lines[part.start : part.end]

    assert text("revert")[-4:] == [
        "    return 2",
        "",
        "    # PROGRAM COUNTER",
        "    # no-op",
    ]
    assert text("first")[-1] == "    return 1"
    assert text("last")[-1] == "    return 3"
    assert text("Holder.member")[-1] == "        # the end of the member"
    assert text("Holder.other") == [
        "    def other(self) -> int:",
        "        return 5",
    ]


def _ending(root: Path, step: str, newer: str | None = None) -> str:
    """Build a recipe with one step over `ENDING`, and return the file."""
    forks = root / "eels" / "src" / "ethereum" / "forks"
    (forks / "old" / "fork.py").write_text(ENDING.format(value=2))
    (forks / "new" / "fork.py").write_text(newer or ENDING.format(value=2))
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(
        'package = "classic"\nbase = "old"\nafter = "old"\n'
        'changes = ["EIP-5"]\n\n[change.EIP-5]\ntitle = "Ending"\n'
        f'reason = "A reason."\nsteps = [{step}]\n'
    )
    build_package(load(recipe), Eels(root / "eels"), root, root / "out")
    return (root / "out" / "classic" / "fork.py").read_text()


def test_remove_function_with_ending_comments(root: Path) -> None:
    """Removing a function removes the comments that end its body."""
    text = _ending(root, '{ remove = ["revert"], in = "fork.py" }')
    assert "revert" not in text and "PROGRAM COUNTER" not in text
    assert "no-op" not in text and "the end of the member" in text
    assert "return 1\n\n\n# The banner of the next function.\n" in text


def test_take_function_with_ending_comments(root: Path) -> None:
    """Taking a function replaces it with the comments that end its body."""
    newer = ENDING.format(value=20).replace("# no-op", "# no-op, newer")
    text = _ending(
        root, '{ take = ["revert"], from = "new", in = "fork.py" }', newer
    )
    assert text == newer
    assert text.count("PROGRAM COUNTER") == 1
    assert "# The banner of the next function.\ndef last()" in text


def test_take_new_function_with_ending_comments(root: Path) -> None:
    """A function that is new is inserted with the comments of its body."""
    forks = root / "eels" / "src" / "ethereum" / "forks"
    whole = ENDING.format(value=2)
    older = (
        whole.split("def revert")[0]
        + "# The banner of the next function."
        + whole.split("# The banner of the next function.")[1]
    )
    newer = ENDING.format(value=2)
    (forks / "old" / "fork.py").write_text(older)
    (forks / "new" / "fork.py").write_text(newer)
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(
        'package = "classic"\nbase = "old"\nafter = "old"\n'
        'changes = ["EIP-5"]\n\n[change.EIP-5]\ntitle = "Ending"\n'
        'reason = "A reason."\n'
        'steps = [{ take = ["revert"], from = "new", in = "fork.py" }]\n'
    )
    build_package(load(recipe), Eels(root / "eels"), root, root / "out")
    text = (root / "out" / "classic" / "fork.py").read_text()
    assert text.count("# no-op") == 1 and "# PROGRAM COUNTER" in text
    assert "# The banner of the next function.\ndef last()" in text


def test_remove_uses_refuses() -> None:
    """A use that cannot be removed by the rules fails."""
    with_else = OLD.replace(
        "        total += periods\n",
        "        total += periods\n    else:\n        total = 0\n",
    )
    with pytest.raises(AlignError, match="cannot remove a use"):
        remove_uses(with_else, ["DELAY"], ["compute"], "old")
    returned = OLD.replace("max(total, LIMIT)", "max(total, DELAY)")
    with pytest.raises(AlignError, match="cannot remove a use"):
        remove_uses(returned, ["DELAY"], ["compute"], "old")


def test_explain(root: Path) -> None:
    """A recipe is described without code."""
    build(root)
    described = explain(load(root / "recipes" / "classic" / "spec.toml"))
    assert "EIP-1: Take from the new fork" in described
    assert "apply to `compute` the change EELS made to it" in described


CHAIN = """
package = "{package}"
base = "old"
after = "{after}"
changes = {changes}
{drop}
{tables}
"""

NOTE = """
[change.{name}]
title = "A note"
reason = "A reason."
notes = [{{ note = "Note.", on = "compute/return", in = "fork.py" }}]
"""


def chain(
    root: Path,
    package: str,
    after: str,
    changes: list[str],
    own: tuple[str, ...] = (),
    drop: str = "",
) -> Path:
    """Write a recipe of a chain and return its path."""
    directory = root / "recipes" / package
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "__init__.py").write_text(MODULE)
    recipe = directory / "spec.toml"
    recipe.write_text(
        CHAIN.format(
            package=package,
            after=after,
            changes="[" + ", ".join(f'"{c}"' for c in changes) + "]",
            drop=f"[drop]\n{drop}" if drop else "",
            tables="".join(NOTE.format(name=name) for name in own),
        )
    )
    return recipe


def test_catalog_through_a_chain(root: Path) -> None:
    """A recipe uses the changes defined by the forks it follows."""
    chain(root, "first", "old", ["EIP-1"], ("EIP-1",))
    chain(root, "second", "first", ["EIP-1", "EIP-2"], ("EIP-2",))
    third = load(chain(root, "third", "second", ["EIP-1", "EIP-2"]))
    assert [c.identifier for c in third.changes] == ["EIP-1", "EIP-2"]
    assert [c.fork for c in third.changes] == ["first", "second"]
    assert third.predecessor is not None
    assert third.predecessor.package == "second"
    described = explain(third)
    assert "It follows second." in described
    assert "Defined by first." in described


def test_after_an_eels_fork(root: Path) -> None:
    """A recipe that follows an EELS fork builds."""
    recipe = load(chain(root, "first", "new", ["EIP-1"], ("EIP-1",)))
    assert recipe.predecessor is None
    build_package(recipe, Eels(root / "eels"), root, root / "out")
    assert "It follows the EELS fork new" in explain(recipe)


def test_unknown_after(root: Path) -> None:
    """An `after` that is neither a recipe nor an EELS fork fails."""
    recipe = load(chain(root, "first", "absent", ["EIP-1"], ("EIP-1",)))
    with pytest.raises(AlignError, match="neither a recipe nor an EELS"):
        build_package(recipe, Eels(root / "eels"), root, root / "out")
    later = load(chain(root, "second", "first", ["EIP-1"]))
    with pytest.raises(AlignError, match="neither a recipe nor an EELS"):
        build_package(later, Eels(root / "eels"), root, root / "out")


@pytest.mark.parametrize(
    ("changes", "own", "drop", "message"),
    [
        (["EIP-2"], ("EIP-2",), "", "EIP-1 of first is neither listed"),
        (
            ["EIP-1"],
            (),
            'EIP-3 = "A reason."\n',
            "drop EIP-3: first does not list it",
        ),
        (
            ["EIP-1"],
            (),
            'EIP-1 = "A reason."\n',
            "EIP-1 is both listed and dropped",
        ),
        (["EIP-1"], (), 'EIP-1 = " "\n', "drop EIP-1 needs a reason"),
        ([], (), "", "EIP-1 of first is neither listed"),
    ],
)
def test_inheritance(
    root: Path,
    changes: list[str],
    own: tuple[str, ...],
    drop: str,
    message: str,
) -> None:
    """Each change of the `after` fork is listed or dropped, once."""
    chain(root, "first", "old", ["EIP-1"], ("EIP-1",))
    with pytest.raises(AlignError, match=message):
        load(chain(root, "second", "first", changes, own, drop))


def test_drop(root: Path) -> None:
    """A dropped change is not applied, and its reason is explained."""
    chain(root, "first", "old", ["EIP-1"], ("EIP-1",))
    recipe = load(
        chain(root, "second", "first", [], (), 'EIP-1 = "Not needed."\n')
    )
    assert recipe.changes == ()
    assert recipe.dropped == (("EIP-1", "Not needed."),)
    assert "EIP-1: dropped\n  Not needed." in explain(recipe)


def test_after_cycle(root: Path) -> None:
    """Forks that follow each other fail."""
    chain(root, "first", "second", [])
    with pytest.raises(AlignError, match="cycle"):
        load(chain(root, "second", "first", []))


def test_after_is_required(root: Path) -> None:
    """A recipe without `after` fails."""
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(
        RECIPE.format(steps=REMOVE).replace('after = "old"\n', "")
    )
    with pytest.raises(AlignError, match="`after` is required"):
        load(recipe)


def test_merge_around_changed_lines() -> None:
    """
    An insertion after a changed line goes before the next line, a removal
    of a changed line is a conflict, and `take_theirs` replaces a changed
    line.
    """
    base = ["a\n", "b\n", "c\n"]
    ours = ["a\n", "B\n", "c\n"]
    inserted = merge(base, ours, ["a\n", "b\n", "new\n", "c\n"])
    assert inserted == ["a\n", "B\n", "new\n", "c\n"]
    with pytest.raises(AlignError, match="conflict: a removed line"):
        merge(base, ours, ["a\n", "c\n"])
    theirs = ["a\n", "T\n", "c\n"]
    with pytest.raises(AlignError, match="conflict"):
        merge(base, ours, theirs)
    assert merge(base, ours, theirs, take_theirs=True) == theirs


def test_rename(root: Path) -> None:
    """A name is read in place of another in the listed symbols only."""
    text = build(
        root,
        '{ rename = "DELAY", to = "LIMIT", in = "fork.py", '
        'within = ["compute"] },',
    )
    assert "    periods = extra - LIMIT\n" in text
    assert "DELAY = Uint(3)\n" in text


def test_remove_imported_name(root: Path) -> None:
    """A removed name that the file imports leaves the import."""
    text = build(
        root,
        '{ remove = ["scale"], in = "fork.py", uses-in = ["TABLE"] },\n'
        '    { remove = ["Ops.OLDOP"], in = "fork.py" },\n'
        '    { remove = ["DELAY"], in = "fork.py", uses-in = ["compute"] },',
    )
    assert "from .other import helper\n" in text
    assert "scale" not in text and "OLDOP" not in text


def test_compute_multiline_and_append_note(root: Path) -> None:
    """
    `compute` replaces an assignment over several lines, and a note in
    `append` mode adds a comment where there is none.
    """
    fork = root / "eels" / "src" / "ethereum" / "forks" / "old" / "fork.py"
    fork.write_text(
        OLD.replace(
            "    total = number * 2\n",
            "    total = (\n        number * 2\n    )\n",
        )
    )
    (root / "own").mkdir()
    (root / "own" / "mine.py").write_text(OWN)
    recipe = RECIPE.replace(
        '    {{ adopt = "compute", between = ["old", "new"], '
        'in = "fork.py" }},\n',
        "",
    )
    (root / "recipes" / "classic" / "spec.toml").write_text(
        recipe.format(
            steps='{ add = "mine.py", own = "own/mine.py" },\n'
            '    { compute = "compute/total#1", with = "periods_of", '
            'module = ".mine", in = "fork.py", expect = "number * 2" },\n'
            '    { note = "Not doubled.", on = "compute/total#1", '
            'in = "fork.py", mode = "append" },\n'
            '    { remove = ["DELAY"], in = "fork.py", '
            'uses-in = ["compute"] },\n'
            '    { remove = ["Ops.OLDOP"], in = "fork.py", '
            'uses-in = ["TABLE"] },'
        )
    )
    build_package(
        load(root / "recipes" / "classic" / "spec.toml"),
        Eels(root / "eels"),
        root,
        root / "out",
    )
    text = (root / "out" / "classic" / "fork.py").read_text()
    assert "    # Not doubled.\n    total = periods_of(extra)\n" in text


UNIONS = """\"\"\"Unions.\"\"\"

from .other import A, B, C

Transaction = A | B | C


def kind(tx: Transaction) -> int:
    \"\"\"Return the kind of a transaction.\"\"\"
    if isinstance(tx, (A, B)):
        return 1
    elif isinstance(tx, B):
        return 2
    return 0
"""


def test_remove_union_member() -> None:
    """
    A removed type leaves unions and `isinstance` tuples, and the `elif`
    branches that read it go.
    """
    imported = "from .other import A, C"
    text = remove_uses(
        UNIONS.replace("from .other import A, B, C", imported),
        ["B"],
        ["Transaction", "kind"],
        "unions",
    )
    assert "Transaction = A | C\n" in text
    assert "    if isinstance(tx, A):\n" in text
    assert "B" not in text.replace('"""', "")
    assert "    elif" not in text


def test_elif_branch_needs_its_condition() -> None:
    """
    An `elif` branch whose condition does not read the removed name is not
    removed for a use in its body.
    """
    text = UNIONS.replace(
        "        return 2\n",
        "        return 2\n    elif tx is None:\n        print(B)\n",
    )
    with pytest.raises(AlignError, match="leaves an empty block"):
        remove_uses(text, ["B"], ["Transaction", "kind"], "unions")
    pruned = remove_uses(
        text, ["B"], ["Transaction", "kind"], "unions", branches=("kind",)
    )
    assert "tx is None" not in pruned and "    elif" not in pruned
    with pytest.raises(AlignError, match="kind has no `elif` branch"):
        remove_uses(
            UNIONS,
            ["B"],
            ["Transaction", "kind"],
            "unions",
            branches=("kind",),
        )


def test_recipe_replaces_a_change_of_the_chain(root: Path) -> None:
    """
    A recipe that defines a change of the chain again applies its own
    definition, and so do the forks that follow it.
    """
    chain(root, "first", "old", ["EIP-1"], ("EIP-1",))
    second = load(chain(root, "second", "first", ["EIP-1"], ("EIP-1",)))
    assert [c.fork for c in second.changes] == ["second"]
    assert "Replaces the change defined by first." in explain(second)
    third = load(chain(root, "third", "second", ["EIP-1"]))
    assert [c.fork for c in third.changes] == ["second"]


INSTRUCTIONS_OLD = '''"""Instructions."""

import enum

from . import memory as memory_instructions


class Ops(enum.Enum):
    """Instructions."""

    ADD = 0x01


op_implementation = {
    Ops.ADD: memory_instructions.add,
}
'''

MEMORY_OLD = '''"""Memory instructions."""

from ..gas import GasCosts


def add(evm: int) -> int:
    """Add."""
    return evm + GasCosts.OPCODE_ADD
'''

GAS_OLD = '''"""Gas."""


class GasCosts:
    """Gas costs."""

    OPCODE_ADD = 3
'''


def test_take_opcode_with_its_gas_costs(root: Path) -> None:
    """
    An instruction is taken with every gas cost its function uses, also
    those that are not named after it.
    """
    forks = root / "eels" / "src" / "ethereum" / "forks"
    copy = '''

def copy(evm: int) -> int:
    """Copy."""
    return evm + GasCosts.COPY_BASE + GasCosts.COPY_PER_WORD
'''
    for name, new in (("old", False), ("new", True)):
        vm = forks / name / "vm"
        (vm / "instructions").mkdir(parents=True)
        (vm / "__init__.py").write_text('"""VM."""\n')
        instructions, memory, gas = INSTRUCTIONS_OLD, MEMORY_OLD, GAS_OLD
        if new:
            instructions = instructions.replace(
                "    ADD = 0x01\n", "    ADD = 0x01\n    COPY = 0x5E\n"
            ).replace(
                "    Ops.ADD: memory_instructions.add,\n",
                "    Ops.ADD: memory_instructions.add,\n"
                "    Ops.COPY: memory_instructions.copy,\n",
            )
            memory += copy
            gas += "    COPY_BASE = 3\n    COPY_PER_WORD = 3\n"
        (vm / "instructions" / "__init__.py").write_text(instructions)
        (vm / "instructions" / "memory.py").write_text(memory)
        (vm / "gas.py").write_text(gas)
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(
        'package = "classic"\nbase = "old"\nafter = "old"\n'
        'changes = ["EIP-5"]\n\n[change.EIP-5]\ntitle = "Copy"\n'
        'reason = "A reason."\n'
        'steps = [{ take-opcode = "COPY", from = "new" }]\n'
    )
    build_package(load(recipe), Eels(root / "eels"), root, root / "out")
    vm = root / "out" / "classic" / "vm"
    assert (
        "    COPY = 0x5E\n"
        in (vm / "instructions" / "__init__.py").read_text()
    )
    assert "def copy(" in (vm / "instructions" / "memory.py").read_text()
    gas = (vm / "gas.py").read_text()
    assert "    COPY_BASE = 3\n    COPY_PER_WORD = 3\n" in gas


def _framework(root: Path, source: str | None) -> Eels:
    """Return a checkout whose Transaction model has the given source."""
    directory = root / "packages/testing/src/execution_testing/test_types"
    directory.mkdir(parents=True)
    if source is not None:
        (directory / "transaction_types.py").write_text(source)
    return Eels(root)


def test_transaction_default_must_be_true(tmp_path: Path) -> None:
    """The guard accepts a default of True and refuses anything else."""
    protected = "class Transaction:\n    protected: bool = Field({}, x=1)\n"
    _framework(
        tmp_path / "true", protected.format("True")
    ).check_transaction_default()
    for name, source in (
        ("false", protected.format("False")),
        ("absent", "class Transaction:\n    pass\n"),
        ("missing", None),
    ):
        eels = _framework(tmp_path / name, source)
        with pytest.raises(AlignError, match="Transaction.protected"):
            eels.check_transaction_default()


def test_transaction_default_of_the_pinned_framework() -> None:
    """
    The EELS checkout of this repository, `.eels/`, has the default that
    the tests rely on.
    """
    checkout = Path(__file__).resolve().parents[2] / ".eels"
    if not (checkout / "src" / "ethereum").is_dir():
        pytest.skip("no EELS checkout in .eels/")
    Eels(checkout).check_transaction_default()


def test_offsets_in_characters(root: Path) -> None:
    """A name after a character of several bytes is replaced in place."""
    forks = root / "eels" / "src" / "ethereum" / "forks"
    for name, source in (("old", OLD), ("new", NEW)):
        (forks / name / "fork.py").write_text(
            source.replace(
                "    periods = extra - DELAY\n",
                '    periods = len("é") + extra - DELAY\n',
            )
        )
    text = build(
        root,
        '{ rename = "DELAY", to = "LIMIT", in = "fork.py", '
        'within = ["compute"] },',
    )
    assert '    periods = len("é") + extra - LIMIT\n' in text


SCHEMA = """
package = "classic"
base = "old"
after = "old"
{top}

[change.EIP-1]
title = "A change"
reason = "A reason."
{change}
"""

STEPS = 'steps = [{ remove = ["compute/return"], in = "fork.py" }]'


@pytest.mark.parametrize(
    ("top", "change", "message"),
    [
        ('changes = ""', STEPS, "`changes` must be a list of strings"),
        ("changes = [1]", STEPS, "`changes` must be a list of strings"),
        ('changes = ["EIP-1"]', 'steps = "wrong"', "`steps` must be a list"),
        ('changes = ["EIP-1"]', 'steps = ["wrong"]', "`steps` must be a list"),
        (
            'changes = ["EIP-1"]',
            STEPS + '\nnotes = "wrong"',
            "`notes` must be a list",
        ),
        ('changes = ["EIP-1"]\ndrop = []', STEPS, "`drop` is a table"),
        (
            'changes = ["EIP-1"]',
            'steps = [{ remove = "compute/return", in = "fork.py" }]',
            "`remove` must be a list of strings",
        ),
        (
            'changes = ["EIP-1"]',
            'steps = [{ take = ["LIMIT"], from = 1, in = "fork.py" }]',
            "`from` must be a string",
        ),
    ],
)
def test_schema(root: Path, top: str, change: str, message: str) -> None:
    """A key of the wrong type fails, naming the recipe and the key."""
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(SCHEMA.format(top=top, change=change))
    with pytest.raises(AlignError, match=message) as error:
        load(recipe)
    assert str(recipe) in str(error.value)


@pytest.mark.parametrize(
    "text",
    [
        "changes = []\nchange = []\n",
        'changes = ["EIP-1"]\nchange = { EIP-1 = "wrong" }\n',
    ],
)
def test_schema_of_change(root: Path, text: str) -> None:
    """`change` is a table of tables."""
    recipe = root / "recipes" / "classic" / "spec.toml"
    recipe.write_text(
        'package = "classic"\nbase = "old"\nafter = "old"\n' + text
    )
    with pytest.raises(
        AlignError, match="`change` must be a table|must be a table"
    ) as error:
        load(recipe)
    assert str(recipe) in str(error.value)


@pytest.mark.parametrize(
    ("steps", "message"),
    [
        (
            '{ remove = ["compute/if#1"], in = "fork.py" },',
            "positional address that changes code needs `expect`",
        ),
        (
            '{ remove = ["compute/return"], in = "fork.py", expect = "max" },',
            "`expect` needs a positional address",
        ),
        (
            '{ remove = ["compute/if#1"], in = "fork.py", '
            'expect = "total < 0" },',
            "does not contain 'total < 0'",
        ),
    ],
)
def test_expect(root: Path, steps: str, message: str) -> None:
    """A positional address that changes code is checked by `expect`."""
    with pytest.raises(AlignError, match=message):
        build(root, steps)


def test_expect_applies(root: Path) -> None:
    """A positional address whose statement has the text applies."""
    text = build(
        root,
        '{ remove = ["compute/if#1"], in = "fork.py", '
        'expect = "periods >= 0" },\n    ' + REMOVE,
    )
    assert "periods >= 0" not in text
    described = explain(load(root / "recipes" / "classic" / "spec.toml"))
    assert "where `compute/if#1` contains `periods >= 0`." in described
