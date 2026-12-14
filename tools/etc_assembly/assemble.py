"""Placing this repository's files in the EELS checkout."""

from __future__ import annotations

import ast
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .adapter.source import top_level_names
from .checkout import check_pristine, fetch, undo
from .layout import (
    CONFTEST,
    DEFAULT,
    FORKS_DIR,
    FRAMEWORK_DIR,
    FRAMEWORK_HOOKS,
    JSON_LOADER_PLUGIN,
    AssemblyError,
    Layout,
    Problems,
    step,
)
from .suites import place_upstream_tests


def assemble(
    copy: bool,
    lock: str = "--locked",
    layout: Layout = DEFAULT,
    keep_going: bool = False,
    strict: bool = False,
) -> None:
    """
    Place this repository's files in the EELS checkout. `lock` is the
    option of `eels_align build` for the locks of the recipes: with
    "--write-lock", the lock of the upstream tests is written too, and
    otherwise checked. With `strict`, a checked lock of a recipe also fails
    on a difference in documentation or comments alone, which is otherwise
    a warning. With `keep_going`, a part that fails is recorded and the
    next one placed, and the assembly fails at the end with every problem
    found.
    """
    fetch(layout)
    undo(layout)
    check_pristine(layout)
    placed: list[str] = []
    patched: list[str] = []
    problems = Problems() if keep_going else None
    try:
        with step(problems):
            place_forks(layout, placed, lock, keep_going, strict)
        with step(problems):
            place_framework(layout, copy, placed, patched)
        with step(problems):
            place_own_tests(layout, copy, placed)
        with step(problems):
            place_upstream_tests(
                layout, placed, lock == "--write-lock", problems
            )
        with step(problems):
            put(
                layout,
                layout.root / "framework" / f"{JSON_LOADER_PLUGIN}.py",
                f"tests/{JSON_LOADER_PLUGIN}.py",
                copy,
                placed,
            )
        with step(problems):
            put(
                layout,
                layout.root / "framework" / f"{CONFTEST}.py",
                "tests/conftest.py",
                copy,
                placed,
            )
    finally:
        layout.manifest.write_text(
            json.dumps({"placed": placed, "patched": patched}, indent=2)
        )
    if problems is not None and problems.messages:
        raise AssemblyError(
            f"{len(problems.messages)} problems:\n"
            + "\n".join(f"- {message}" for message in problems.messages)
        )
    mode = "copied" if copy else "linked"
    print(
        f"Assembled .eels/ ({mode}): {len(placed)} paths placed, "
        f"{len(patched)} upstream files patched.",
        file=sys.stderr,
    )


def put(
    layout: Layout, source: Path, rel: str, copy: bool, placed: list[str]
) -> None:
    """Link or copy a file or directory of this repository in."""
    target = layout.eels / rel
    if target.exists() or target.is_symlink():
        raise AssemblyError(
            f"{rel} already exists upstream; refusing to overwrite it"
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    placed.append(rel)
    if not copy:
        target.symlink_to(source)
    elif source.is_dir():
        # Plain copies get a fresh modification time, so Python does not
        # reuse bytecode cached for an earlier version of the file.
        shutil.copytree(
            source,
            target,
            copy_function=shutil.copy,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    else:
        shutil.copy(source, target)


def _entries(directory: Path) -> list[Path]:
    return list(directory.iterdir()) if directory.is_dir() else []


def place_forks(
    layout: Layout,
    placed: list[str],
    lock: str = "--locked",
    keep_going: bool = False,
    strict: bool = False,
) -> None:
    """
    Build the fork package of every recipe into the checkout, with the
    alignment library, which runs in the environment of the checkout. With
    `keep_going`, every recipe is built that can be, and the library
    prints every step that failed. With `strict`, a checked lock fails on
    a difference in documentation or comments alone.
    """
    recipes = sorted((layout.root / "recipes").glob("*/spec.toml"))
    if not recipes:
        return
    for recipe in recipes:
        rel = f"{FORKS_DIR}/{recipe.parent.name}"
        if (layout.eels / rel).exists():
            raise AssemblyError(
                f"{rel} already exists upstream; refusing to overwrite it"
            )
        placed.append(rel)
    command = ["uv", "run", "python", "-m", "eels_align", "build"]
    command += [str(recipe) for recipe in recipes]
    command += [
        "--eels",
        ".",
        "--root",
        str(layout.root),
        "--out",
        FORKS_DIR,
        lock,
    ]
    if keep_going:
        command.append("--keep-going")
    if strict and lock == "--locked":
        command.append("--strict")
    result = subprocess.run(
        command,
        cwd=layout.eels,
        env={**os.environ, "PYTHONPATH": str(layout.root)},
        stdout=subprocess.DEVNULL,
    )
    if result.returncode != 0:
        raise AssemblyError(
            "the fork packages could not be built; the errors of "
            "eels_align are above"
        )


def place_framework(
    layout: Layout, copy: bool, placed: list[str], patched: list[str]
) -> None:
    """Place the framework files and add the import line to their hooks."""
    for name, hook in FRAMEWORK_HOOKS.items():
        source = layout.root / "framework" / name
        if not source.exists():
            continue
        hook_rel = f"{FRAMEWORK_DIR}/{hook}"
        check_shadowing(layout, source, hook_rel)
        put(layout, source, f"{FRAMEWORK_DIR}/{name}", copy, placed)
        line = (
            f"from .{source.stem} import *  # noqa: F401,F403 (ETC assembly)\n"
        )
        with open(layout.eels / hook_rel, "a") as f:
            f.write("\n" + line)
        patched.append(hook_rel)


def check_shadowing(layout: Layout, source: Path, hook_rel: str) -> None:
    """
    Refuse a framework file that defines a name the upstream module it is
    imported into already has: the import would replace it silently.
    """
    ours = {
        node.name
        for node in ast.parse(source.read_text()).body
        if isinstance(node, ast.ClassDef)
    }
    theirs = top_level_names(ast.parse((layout.eels / hook_rel).read_text()))
    clash = sorted(ours & theirs)
    if clash:
        raise AssemblyError(
            f"{hook_rel} already defines {', '.join(clash)}, which "
            f"framework/{source.name} would replace"
        )


def place_own_tests(layout: Layout, copy: bool, placed: list[str]) -> None:
    """
    Place the test directories of this repository. A directory without a
    Python file below it holds no tests (an empty leftover), and is left
    out.
    """
    for entry in sorted(_entries(layout.root / "tests")):
        if (
            entry.is_dir()
            and entry.name != "__pycache__"
            and any(entry.rglob("*.py"))
        ):
            put(layout, entry, f"tests/{entry.name}", copy, placed)
