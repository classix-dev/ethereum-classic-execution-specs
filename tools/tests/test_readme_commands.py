"""
The commands of `tools/etc.py` that the documentation shows are those of
the tool.

The examples are the lines of the code blocks of README.md that start with
`tools/etc.py`, and the lines of the usage in the docstring of
`tools/etc.py`. Each of the two must:

- name every command of the tool, and no other: the commands of its parser
  and those it passes through (`PASS_THROUGH`);
- for a command of the parser, name every option the parser defines for
  it, and no other;
- for `ommers` and `difficulty`, which run a program of this repository,
  name every option of that program, and no other, besides `--copy`, which
  every passed-through command takes, and `--chain-id`, which the tool adds
  unless it is given.

The options of the programs that `fill`, `run` and `validate` run are not
checked. An example in CONTRIBUTING.md must name a command of the tool and,
for a command of the parser, only options it defines.

An example of the alignment library (`-m eels_align`) in README.md,
CONTRIBUTING.md or recipes/README.md must name a command of its parser,
with options that command defines.
"""

import argparse
import ast
import importlib
import re
from collections.abc import Callable
from pathlib import Path

import pytest
from etc_assembly.cli import PASS_THROUGH, build_parser

ROOT = Path(__file__).resolve().parents[2]
TOOL = "tools/etc.py"
PROGRAMS = {"ommers": "tools/ommers", "difficulty": "tools/difficulty"}
"""Passed-through commands that run a program of this repository."""
WRAPPER_OPTIONS = {"--copy", "--chain-id"}
OPTION = re.compile(r"^\[?(--[a-z][a-z-]*)")
EELS_ALIGN = re.compile(r"-m eels_align (\S+)(.*)")
"""An example of the alignment library: its command and the rest."""


def parser_options(
    parser: argparse.ArgumentParser | None = None,
) -> dict[str, set[str]]:
    """
    Return the options of each command of a parser, by default that of
    the tool.
    """
    parser = parser or build_parser()
    commands = next(
        action
        for action in parser._actions
        if isinstance(action, argparse._SubParsersAction)
    )
    return {
        name: {
            option
            for action in command._actions
            for option in action.option_strings
            if option not in ("-h", "--help")
        }
        for name, command in commands.choices.items()
    }


def program_options(directory: str) -> set[str]:
    """Return the options that the `__main__` of a program adds."""
    tree = ast.parse((ROOT / directory / "__main__.py").read_text())
    return {
        argument.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "add_argument"
        for argument in node.args
        if isinstance(argument, ast.Constant)
        and isinstance(argument.value, str)
        and argument.value.startswith("--")
    }


def code_lines(markdown: str) -> list[str]:
    """
    Return the lines of the fenced code blocks of a Markdown text. A line
    that ends in a backslash is joined with the next one.
    """
    found: list[str] = []
    fence = ""
    for line in markdown.split("\n"):
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            if not fence:
                fence = stripped[:3]
            elif stripped.startswith(fence):
                fence = ""
            continue
        if fence:
            if found and found[-1].endswith("\\"):
                found[-1] = f"{found[-1][:-1]}{stripped}"
            else:
                found.append(stripped)
    return found


def usage_lines() -> list[str]:
    """Return the lines of the usage in the docstring of `tools/etc.py`."""
    docstring = ast.get_docstring(ast.parse((ROOT / TOOL).read_text()))
    assert docstring is not None
    usage = docstring.split("Usage:\n", 1)[1]
    return [line.strip() for line in usage.split("\n")]


def examples(lines: list[str]) -> dict[str, set[str]]:
    """Return the options that the examples give each command."""
    found: dict[str, set[str]] = {}
    for line in lines:
        words = line.split("#", 1)[0].split()
        if len(words) < 2 or words[0] != TOOL:
            continue
        options = found.setdefault(words[1], set())
        for word in words[2:]:
            match = OPTION.match(word)
            if match:
                options.add(match[1])
    return found


def expected() -> dict[str, set[str] | None]:
    """
    Return the options each command must be shown with, or None where they
    are not checked.
    """
    commands: dict[str, set[str] | None] = {
        **parser_options(),
        **dict.fromkeys(PASS_THROUGH),
    }
    for command, directory in PROGRAMS.items():
        commands[command] = program_options(directory)
    return commands


@pytest.mark.parametrize(
    "source",
    [
        pytest.param(
            lambda: code_lines((ROOT / "README.md").read_text()),
            id="README.md",
        ),
        pytest.param(usage_lines, id="usage of tools/etc.py"),
    ],
)
def test_documented_commands(source: Callable[[], list[str]]) -> None:
    """
    The README and the usage of the tool name every command and option of
    the tool, and no other.
    """
    shown = examples(source())
    commands = expected()
    assert sorted(shown) == sorted(commands)
    for command, options in commands.items():
        if options is None:
            continue
        if command in PROGRAMS:
            options = options - WRAPPER_OPTIONS
            assert shown[command] - WRAPPER_OPTIONS == options, command
        else:
            assert shown[command] == options, command


def test_contributing_commands() -> None:
    """
    The examples of CONTRIBUTING.md name commands of the tool, with
    options they have.
    """
    shown = examples(code_lines((ROOT / "CONTRIBUTING.md").read_text()))
    commands = expected()
    assert set(shown) <= set(commands)
    for command, options in shown.items():
        allowed = commands[command]
        if command in PROGRAMS:
            options = options - WRAPPER_OPTIONS
        if allowed is not None:
            assert options <= allowed, command


def test_examples() -> None:
    """The options of an example are read from its words."""
    lines = [
        "tools/etc.py assemble [--copy] [--keep-going]",
        "                                 # --strict is a comment here",
        "tools/etc.py package --output=DIR fixtures  # --other",
        "python3 tools/etc.py lock",
    ]
    assert examples(lines) == {
        "assemble": {"--copy", "--keep-going"},
        "package": {"--output"},
    }


def test_eels_align_commands(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    The examples of the alignment library name commands of its parser,
    with options they have.
    """
    monkeypatch.syspath_prepend(str(ROOT))
    commands = parser_options(
        importlib.import_module("eels_align.__main__").build_parser()
    )
    shown = []
    for name in ("README.md", "CONTRIBUTING.md", "recipes/README.md"):
        for line in code_lines((ROOT / name).read_text()):
            match = EELS_ALIGN.search(line)
            if match is None:
                continue
            shown.append(match[1])
            assert match[1] in commands, line
            options = {
                found[1]
                for word in match[2].split()
                if (found := OPTION.match(word)) is not None
            }
            assert options <= commands[match[1]], line
    assert {"explain", "drift"} <= set(shown)
