"""Command line of the alignment library."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import AlignError, Eels, build_package, explain, load
from .drift import report


def build_parser() -> argparse.ArgumentParser:
    """Return the parser of the command line."""
    parser = argparse.ArgumentParser(prog="eels_align", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="build the packages of recipes")
    build.add_argument(
        "recipes", nargs="+", type=Path, help="the spec.toml of each recipe"
    )
    build.add_argument(
        "--out",
        required=True,
        type=Path,
        help="the directory the packages are built into",
    )
    build.add_argument(
        "--eels", default=Path.cwd(), type=Path, help="the EELS checkout"
    )
    build.add_argument(
        "--root",
        type=Path,
        help="the repository of the recipes (default: above recipes/)",
    )
    locks = build.add_mutually_exclusive_group()
    locks.add_argument(
        "--locked",
        action="store_const",
        const="check",
        dest="lock",
        default="ignore",
        help="fail if the package differs from the lock of the recipe in "
        "code, and warn if it differs in documentation or comments",
    )
    locks.add_argument(
        "--write-lock",
        action="store_const",
        const="write",
        dest="lock",
        help="write the lock of the recipe",
    )
    build.add_argument(
        "--strict",
        action="store_true",
        help="with --locked, fail also if the package differs from the "
        "lock in documentation or comments alone (used by CI)",
    )
    build.add_argument(
        "--keep-going",
        action="store_true",
        help="apply every step that applies and build every recipe, then "
        "fail with all the steps and recipes that failed",
    )
    described = commands.add_parser("explain", help="describe recipes")
    described.add_argument(
        "recipes", nargs="+", type=Path, help="the spec.toml of each recipe"
    )
    drift = commands.add_parser(
        "drift",
        help="list what changes in the built packages between two EELS "
        "checkouts, or between the locks and a checkout, with the EELS "
        "commits that change it",
    )
    drift.add_argument(
        "recipes", nargs="+", type=Path, help="the spec.toml of each recipe"
    )
    drift.add_argument(
        "--new", required=True, type=Path, help="the new EELS checkout"
    )
    drift.add_argument(
        "--old",
        type=Path,
        help="the old EELS checkout (default: compare with the locks, "
        "written from the commit of eels.toml)",
    )
    drift.add_argument(
        "--root",
        type=Path,
        help="the repository of the recipes (default: above recipes/)",
    )
    return parser


def main(arguments: list[str]) -> int:
    """Run the command line."""
    parser = build_parser()
    options = parser.parse_args(arguments)
    if getattr(options, "strict", False) and options.lock != "check":
        parser.error("--strict needs --locked")
    try:
        if options.command == "drift":
            return _drift(options)
        if options.command == "build":
            Eels(options.eels.resolve()).check_transaction_default()
        failed = []
        for path in options.recipes:
            if options.command == "explain":
                print(explain(load(path.resolve())))
                continue
            root = options.root or path.resolve().parent.parent.parent
            try:
                recipe = load(path.resolve())
                built = build_package(
                    recipe,
                    Eels(options.eels.resolve()),
                    root,
                    options.out,
                    options.lock,
                    options.keep_going,
                    options.strict,
                )
            except AlignError as error:
                if not options.keep_going:
                    raise
                print(f"error: {error}", file=sys.stderr)
                failed.append(path.parent.name)
                continue
            for warning in built.warnings:
                print(f"warning: {warning}", file=sys.stderr)
            own = sum(o.startswith("own:") for o in built.origin.values())
            same = len(built.files) - len(built.changed) - own
            print(
                f"built {options.out / recipe.package}: {len(built.files)} "
                f"files, {same} as in EELS, {len(built.changed)} changed, "
                f"{own} of this repository"
            )
        if failed:
            print(f"error: not built: {', '.join(failed)}", file=sys.stderr)
            return 1
    except AlignError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


def _drift(options: argparse.Namespace) -> int:
    """Print what changes in the built packages between two checkouts."""
    recipes = [load(path.resolve()) for path in options.recipes]
    root = options.root or options.recipes[0].resolve().parent.parent.parent
    text, complete = report(
        recipes,
        Eels(options.new.resolve()),
        root.resolve(),
        Eels(options.old.resolve()) if options.old else None,
    )
    print(text, end="")
    return 0 if complete else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
