"""
What changes in the fork packages between two EELS commits.

`report` builds the package of each recipe from a new EELS checkout and
compares it with the package built from an old checkout or, without one,
with the lock of the recipe. For each recipe it lists every file of the
package that differs, whatever its kind, the modules of `src/ethereum` and
the EIP classes of the test framework that the package depends on and that
differ, and for each the EELS commits between the two that touch the
upstream files it comes from, with their subjects. The commits are read
from the git history of the new checkout, which must hold the old commit:
the HEAD of the old checkout, or the commit of `eels.toml`.
"""

from __future__ import annotations

import subprocess
import tempfile
import tomllib
from pathlib import Path

from .build import Build, build_package
from .eels import FRAMEWORK_EIPS, Eels
from .errors import AlignError
from .lock import Difference, Lock, compare, lock_path
from .recipe import Recipe


def recipe_forks(recipe: Recipe, eels: Eels) -> list[str]:
    """
    Return the EELS forks the package of a recipe takes code from: its
    base, and every EELS fork a step of its changes names.
    """
    forks = {recipe.base}
    for change in recipe.changes:
        for step in change.steps:
            for value in vars(step).values():
                values = value if isinstance(value, tuple) else (value,)
                forks |= {v for v in values if v in eels.forks}
    return sorted(forks)


def _build(recipe: Recipe, eels: Eels, root: Path) -> Build:
    """Build the package of a recipe in a temporary directory."""
    with tempfile.TemporaryDirectory() as out:
        return build_package(recipe, eels, root, Path(out), keep_going=True)


def _head(checkout: Path) -> str:
    return _git(checkout, "rev-parse", "HEAD").strip()


def _git(checkout: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=checkout,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise AlignError(f"git {' '.join(arguments[:2])}: {result.stderr}")
    return result.stdout


def pinned(root: Path) -> str:
    """Return the EELS commit of `eels.toml` in the repository of recipes."""
    with open(root / "eels.toml", "rb") as file:
        commit = tomllib.load(file)["eels"]["commit"]
    assert isinstance(commit, str)
    return commit


class History:
    """The EELS commits between two commits, by the files they touch."""

    def __init__(self, checkout: Path, old: str, new: str) -> None:
        self.checkout = checkout
        self.range = f"{old}..{new}"
        self.cache: dict[tuple[str, ...], list[str]] = {}

    def commits(self, paths: list[str]) -> list[str]:
        """Return the commits that touch any of `paths`, newest first."""
        key = tuple(sorted(paths))
        if key not in self.cache:
            output = _git(
                self.checkout,
                "log",
                "--format=%h %s",
                self.range,
                "--",
                *key,
            )
            self.cache[key] = output.splitlines()
        return self.cache[key]


def upstream_paths(
    difference: Difference, forks: list[str], kind: str
) -> list[str]:
    """Return the EELS files a difference can come from."""
    if difference.section == "modules":
        return [f"src/{difference.name}"]
    if difference.section == "mixins":
        return [f"{FRAMEWORK_EIPS}/{difference.name}"]
    if kind == "own":
        return []
    return [f"src/ethereum/forks/{fork}/{difference.name}" for fork in forks]


def report(
    recipes: list[Recipe], new: Eels, root: Path, old: Eels | None = None
) -> tuple[str, bool]:
    """
    Compare the package of each recipe built from `new` with that built
    from `old`, or with its lock. Return the report, and whether every
    package could be built.
    """
    start = _head(old.root) if old else pinned(root)
    against = f"EELS {start[:12]}" if old else "the locks"
    history = History(new.root, start, "HEAD")
    lines = [f"EELS {_head(new.root)[:12]} against {against}"]
    complete = True
    for recipe in recipes:
        try:
            built = _build(recipe, new, root)
            if old is None:
                before = Lock.read(lock_path(recipe))
            else:
                before = _build(recipe, old, root).lock()
        except AlignError as error:
            complete = False
            lines += ["", f"{recipe.package}: cannot be compared:", str(error)]
            continue
        current = built.lock()
        differences = compare(before, current)
        forks = recipe_forks(recipe, new)
        lines += [
            "",
            f"{recipe.package} (base {recipe.base}): "
            f"{len(differences)} "
            + ("difference" if len(differences) == 1 else "differences"),
        ]
        for difference in differences:
            entry = current.sections[difference.section].get(
                difference.name
            ) or before.sections[difference.section].get(difference.name)
            kind = entry.kind if entry else ""
            label = f" [{kind}]" if kind else ""
            lines.append(f"  {difference.describe()}{label}")
            paths = upstream_paths(difference, forks, kind)
            if not paths:
                continue
            try:
                commits = history.commits(paths)
            except AlignError as error:
                lines.append(f"      commits not available: {error}")
                continue
            lines += [f"      {commit}" for commit in commits]
            if not commits:
                lines.append("      no EELS commit in the range touches it")
    return "\n".join(lines) + "\n", complete
