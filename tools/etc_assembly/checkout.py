"""The checkout of the pinned EELS commit in `.eels/`."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from .layout import DEFAULT, AssemblyError, Layout


def git(
    *args: str,
    layout: Layout = DEFAULT,
    capture: bool = False,
) -> str:
    """
    Run git in the EELS checkout, and return its output. A git command that
    fails is an `AssemblyError` that names it.
    """
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=layout.eels,
            check=True,
            text=True,
            stdout=subprocess.PIPE if capture else None,
        )
    except subprocess.CalledProcessError as error:
        raise AssemblyError(
            f"`git {' '.join(args)}` failed in {layout.eels} "
            f"(exit status {error.returncode})"
        ) from error
    return result.stdout.strip() if capture else ""


def pinned(layout: Layout = DEFAULT) -> tuple[str, str]:
    """Return the EELS repository and commit pinned in eels.toml."""
    with open(layout.root / "eels.toml", "rb") as f:
        config = tomllib.load(f)["eels"]
    return config["repository"], config["commit"]


def fetch(layout: Layout = DEFAULT) -> None:
    """Make sure `.eels/` is a checkout of the pinned commit."""
    repository, commit = pinned(layout)
    if not (layout.eels / ".git").exists():
        layout.eels.mkdir(exist_ok=True)
        git("init", "-q", layout=layout)
        git("remote", "add", "origin", repository, layout=layout)
    head = (
        git("rev-parse", "--verify", "-q", "HEAD", layout=layout, capture=True)
        if _has_head(layout)
        else ""
    )
    if head == commit:
        return
    undo(layout)
    print(f"Fetching EELS {commit}", file=sys.stderr)
    git("fetch", "-q", "--depth", "1", "origin", commit, layout=layout)
    git("checkout", "-q", "--detach", "FETCH_HEAD", layout=layout)


def _has_head(layout: Layout) -> bool:
    return (
        subprocess.run(
            ["git", "rev-parse", "--verify", "-q", "HEAD"],
            cwd=layout.eels,
            stdout=subprocess.DEVNULL,
        ).returncode
        == 0
    )


def undo(layout: Layout = DEFAULT) -> None:
    """Remove everything the previous assembly placed in the checkout."""
    if not layout.manifest.exists():
        return
    manifest = json.loads(layout.manifest.read_text())
    for rel in manifest["placed"] + manifest["patched"]:
        _remove_bytecode(layout.eels / rel)
    for rel in manifest["placed"]:
        path = layout.eels / rel
        if path.is_symlink() or path.is_file():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)
    if manifest["patched"]:
        git("checkout", "-q", "--", *manifest["patched"], layout=layout)
    layout.manifest.unlink()


def _remove_bytecode(path: Path) -> None:
    """
    Delete the cached bytecode of a module placed or patched in the checkout.

    Python trusts a cached module when the source keeps its size and
    modification second, so an edit that keeps both would otherwise run the
    old code.
    """
    if path.suffix == ".py":
        for cached in path.parent.glob(f"__pycache__/{path.stem}.*.pyc"):
            cached.unlink()


def check_pristine(layout: Layout = DEFAULT) -> None:
    """Refuse to assemble over edits made to upstream files in `.eels/`."""
    changed = git(
        "status",
        "--porcelain",
        "--untracked-files=no",
        layout=layout,
        capture=True,
    )
    if changed:
        raise AssemblyError(
            "Tracked files in .eels/ were modified outside the assembly:\n"
            f"{changed}\n"
            "Changes belong in this repository. Run `tools/etc.py clean` to "
            "discard them."
        )


def clean(layout: Layout = DEFAULT) -> None:
    """Undo the assembly and discard edits to the checkout."""
    undo(layout)
    git("checkout", "-q", "--", ".", layout=layout)
