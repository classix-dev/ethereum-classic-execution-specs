"""
Recipes: the description of a fork package as an EELS fork plus changes.

A fork has one directory, named after its package, e.g.
`recipes/spiral/`, with:

    spec.toml     The recipe: the specification of the fork as EELS plus
                  changes.
    eels.lock     The digests of every file of the built package, and
                  of the EELS modules and framework EIP classes it
                  depends on, as built from the pinned EELS commit (see
                  `lock`).
    __init__.py   The `__init__.py` of the package: the documentation of
                  the fork and its activation.

The recipe is a TOML file:

    package   Name of the package, which is also the name of the
              directory, e.g. "spiral".
    base      The EELS fork every file comes from unless a change says
              otherwise.
    after     The fork this one follows: the package of another recipe
              in the same directory of recipes, or an EELS fork that has
              no recipe, which applies no change.
    changes   The identifiers of the changes to apply, in order.
    drop      Optional table of the changes of the `after` fork that this
              fork does not apply, each with the reason as a string.

    [change.<identifier>]
    title     What the change is, in a few words.
    reason    Why the package differs from the base here.
    steps     The steps, as inline tables (see `steps`).
    notes     Optional comments to put in the code, as tables with the
              keys `note`, `on`, `in` and `mode`. They come after the steps.

The identifier of a change is the EIP or ECIP it stands for. A change is
defined in the recipe of the fork that introduced it. A recipe can use the
changes it defines and those its `after` fork can use. Every change it
defines must be listed in `changes`. A recipe can define a change of the
`after` chain again, for a fork that departs from it, such as the first
fork to adopt an EIP that the forks before it left out: its definition
replaces the one of the chain, for this fork and the forks that follow it.
Every change listed by the `after` fork must be listed in `changes` or in
`drop`, and only those can be dropped. Unknown keys fail.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import AlignError
from .steps import Step, read_step

RECIPE_KEYS = {"package", "base", "after", "changes", "drop", "change"}
RECIPE_FILE = "spec.toml"
MODULE_FILE = "__init__.py"
CHANGE_KEYS = {"title", "reason", "steps", "notes"}


@dataclass(frozen=True)
class Change:
    """A named and reasoned group of steps."""

    identifier: str
    title: str
    reason: str
    steps: tuple[Step, ...]
    fork: str
    """The package of the recipe that defines the change."""


@dataclass(frozen=True)
class Recipe:
    """A fork package described as an EELS fork plus changes."""

    path: Path
    package: str
    base: str
    after: str
    """The fork this one follows: a recipe or an EELS fork."""
    predecessor: Recipe | None
    """The recipe of `after`, or None when `after` is an EELS fork."""
    module: Path
    changes: tuple[Change, ...]
    dropped: tuple[tuple[str, str], ...]
    """The changes of `after` not applied, with the reason of each."""
    catalog: tuple[Change, ...]
    """The changes the recipe can use: its own and those of `after`."""


def _load(path: Path) -> dict[str, Any]:
    try:
        with open(path, "rb") as file:
            return tomllib.load(file)
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise AlignError(f"{path}: {error}") from error


def _tables(where: str, table: dict[str, Any], key: str) -> list[Any]:
    """Return the list of tables under `key`, which may be absent."""
    value = table.get(key, [])
    if not isinstance(value, list) or not all(
        isinstance(item, dict) for item in value
    ):
        raise AlignError(f"{where}: `{key}` must be a list of tables")
    return value


def _read_change(
    identifier: str, table: object, path: Path, fork: str
) -> Change:
    where = f"{path}: change {identifier}"
    if not isinstance(table, dict):
        raise AlignError(f"{where}: must be a table")
    unknown = sorted(set(table) - CHANGE_KEYS)
    if unknown:
        raise AlignError(f"{where}: unknown keys {unknown}")
    for key in ("title", "reason"):
        if not isinstance(table.get(key), str) or not table[key].strip():
            raise AlignError(f"{where}: `{key}` is required")
    notes = _tables(where, table, "notes")
    steps = _tables(where, table, "steps") + notes
    if not steps:
        raise AlignError(f"{where}: no steps")
    if any("note" not in note for note in notes):
        raise AlignError(f"{where}: `notes` holds only notes")
    try:
        read = tuple(read_step(step) for step in steps)
    except AlignError as error:
        raise AlignError(f"{where}: {error}") from error
    return Change(
        identifier,
        table["title"],
        " ".join(table["reason"].split()),
        read,
        fork,
    )


def _drops(path: Path, data: dict[str, Any]) -> dict[str, str]:
    drop = data.get("drop", {})
    if not isinstance(drop, dict):
        raise AlignError(f"{path}: `drop` is a table")
    for name, reason in drop.items():
        if not isinstance(reason, str) or not reason.strip():
            raise AlignError(f"{path}: drop {name} needs a reason")
    return {name: " ".join(reason.split()) for name, reason in drop.items()}


def load(path: Path) -> Recipe:
    """
    Read and check a recipe, and the recipes of the forks it follows.
    """
    return _load_recipe(path, ())


def _load_recipe(path: Path, following: tuple[Path, ...]) -> Recipe:
    if path.resolve() in following:
        chain = " -> ".join(p.parent.name for p in (*following, path))
        raise AlignError(f"{path}: `after` makes a cycle: {chain}")
    data = _load(path)
    unknown = sorted(set(data) - RECIPE_KEYS)
    if unknown:
        raise AlignError(f"{path}: unknown keys {unknown}")
    for key in ("package", "base", "after"):
        if not isinstance(data.get(key), str) or not data[key]:
            raise AlignError(f"{path}: `{key}` is required")
    if path.name != RECIPE_FILE:
        raise AlignError(f"{path}: a recipe is named {RECIPE_FILE}")
    if data["package"] != path.parent.name:
        raise AlignError(
            f"{path}: the directory must be named after the package"
        )
    package = data["package"]
    after = path.parent.parent / data["after"] / RECIPE_FILE
    predecessor = (
        _load_recipe(after, (*following, path.resolve()))
        if after.is_file()
        else None
    )
    inherited = (
        {change.identifier: change for change in predecessor.catalog}
        if predecessor
        else {}
    )
    tables = data.get("change", {})
    if not isinstance(tables, dict):
        raise AlignError(f"{path}: `change` must be a table of changes")
    own = {
        identifier: _read_change(identifier, table, path, package)
        for identifier, table in tables.items()
    }
    known = {**inherited, **own}
    listed = data.get("changes", [])
    if not isinstance(listed, list) or not all(
        isinstance(name, str) for name in listed
    ):
        raise AlignError(f"{path}: `changes` must be a list of strings")
    drops = _drops(path, data)
    previous = (
        [change.identifier for change in predecessor.changes]
        if predecessor
        else []
    )
    problems = [f"no change {name}" for name in listed if name not in known]
    problems += [
        f"change {name} is not listed in `changes`"
        for name in own
        if name not in listed
    ]
    if len(set(listed)) != len(listed):
        problems.append("`changes` repeats a change")
    problems += [
        f"change {name} of {data['after']} is neither listed in `changes` "
        f"nor dropped"
        for name in previous
        if name not in listed and name not in drops
    ]
    problems += [
        f"drop {name}: {data['after']} does not list it"
        for name in drops
        if name not in previous
    ]
    problems += [
        f"change {name} is both listed and dropped"
        for name in drops
        if name in listed
    ]
    if problems:
        raise AlignError(f"{path}: " + "; ".join(problems))
    return Recipe(
        path,
        package,
        data["base"],
        data["after"],
        predecessor,
        path.parent / MODULE_FILE,
        tuple(known[name] for name in listed),
        tuple(drops.items()),
        tuple(known.values()),
    )


def first(recipe: Recipe) -> Recipe:
    """Return the first recipe of the chain of forks `recipe` follows."""
    while recipe.predecessor:
        recipe = recipe.predecessor
    return recipe


def explain(recipe: Recipe) -> str:
    """Describe a recipe in plain text."""
    lines = [
        f"{recipe.package}: the EELS fork {recipe.base}, with "
        f"{len(recipe.changes)} changes.",
    ]
    if recipe.predecessor:
        lines.append(f"It follows {recipe.after}.")
    else:
        lines.append(
            f"It follows the EELS fork {recipe.after}, which has no recipe "
            f"and applies no change."
        )
    for name, reason in recipe.dropped:
        lines += ["", f"{name}: dropped", f"  {reason}"]
    replaced = (
        {
            change.identifier: change.fork
            for change in recipe.predecessor.catalog
        }
        if recipe.predecessor
        else {}
    )
    for change in recipe.changes:
        lines += ["", f"{change.identifier}: {change.title}"]
        if change.fork != recipe.package:
            lines.append(f"  Defined by {change.fork}.")
        elif change.identifier in replaced:
            lines.append(
                f"  Replaces the change defined by "
                f"{replaced[change.identifier]}."
            )
        lines.append(f"  {change.reason}")
        lines += [f"  - {step.describe()}" for step in change.steps]
    return "\n".join(lines) + "\n"
