#!/usr/bin/env python3
"""
Check the conventions of the files of this repository that git tracks.

- No text file contains an em dash.
- In a Markdown file, a paragraph or a list item is one line: a line of
  text does not continue the line before it. Code blocks, tables,
  headings, HTML, block quotes, rules, link definitions and lines after a
  hard break (two spaces or a backslash at the end of the line before)
  are left as they are.
- A relative link of a Markdown file names a tracked file or a directory
  that holds one, and its anchor, in the same file or in another Markdown
  file, is the slug GitHub gives a heading of that file.

Usage:
    python3 tools/check_conventions.py [ROOT]

ROOT is the root of the repository, by default the one this file is in.
Every problem is printed as `path:line: message`, and the exit status is 1
if there is any. Only the Python standard library is used.
"""

from __future__ import annotations

import posixpath
import re
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

EM_DASH = "\u2014"

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
ITEM = re.compile(r"^\s*([-*+]|\d+[.)])\s+")
RULE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
DEFINITION = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*<?([^\s>]+)>?")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?:\s+(.*?))?(?:\s+#+)?\s*$")
INLINE_LINK = re.compile(
    r"!?\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(\s*<?([^\s)>]*)>?(?:\s+[^)]*)?\)"
)
CODE_SPAN = re.compile(r"(`+)(.+?)\1")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


@dataclass(frozen=True)
class Problem:
    """A line that breaks a convention."""

    path: str
    line: int
    message: str

    def __str__(self) -> str:
        """Return the problem as `path:line: message`."""
        return f"{self.path}:{self.line}: {self.message}"


def tracked_files(root: Path) -> list[str]:
    """Return the paths of the files git tracks below `root`."""
    output = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=root,
        capture_output=True,
        check=True,
    ).stdout
    return [name for name in output.decode().split("\0") if name]


def read_text(path: Path) -> str | None:
    """Return the text of a file, or None if it is not UTF-8 text."""
    data = path.read_bytes()
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def em_dashes(path: str, text: str) -> list[Problem]:
    """Return a problem for each line of a text with an em dash."""
    return [
        Problem(path, number, "em dash (U+2014)")
        for number, line in enumerate(text.split("\n"), 1)
        if EM_DASH in line
    ]


def outside_fences(text: str) -> Iterator[tuple[int, str, bool]]:
    """
    Yield the number and text of each line of Markdown, and whether it is
    a fence line or inside a fenced code block.
    """
    fence = ""
    for number, line in enumerate(text.split("\n"), 1):
        match = FENCE.match(line)
        if fence:
            if (
                match
                and match[1][0] == fence[0]
                and len(match[1]) >= len(fence)
                and not line[match.end() :].strip()
            ):
                fence = ""
            yield number, line, True
        elif match:
            fence = match[1]
            yield number, line, True
        else:
            yield number, line, False


def _special(line: str) -> bool:
    """
    Whether a line is a heading, a table row, HTML, a block quote, a rule
    or a link definition, which never continue a paragraph.
    """
    stripped = line.lstrip()
    return bool(
        stripped.startswith(("#", "|", "<", ">"))
        or RULE.match(line)
        or DEFINITION.match(line)
    )


def _hard_break(line: str) -> bool:
    return line.endswith(("  ", "\\"))


def wrapped_lines(path: str, text: str) -> list[Problem]:
    """
    Return a problem for each line of Markdown that continues a paragraph
    or a list item started on a line before it.
    """
    problems = []
    joinable = False
    for number, line, fenced in outside_fences(text):
        if fenced or not line.strip() or _special(line):
            joinable = False
            continue
        if joinable and not ITEM.match(line):
            problems.append(
                Problem(
                    path,
                    number,
                    "line continues the paragraph or list item above; "
                    "write it as one line",
                )
            )
        joinable = not _hard_break(line)
    return problems


def _blank_code(line: str) -> str:
    """Replace the code spans of a line with spaces."""
    return CODE_SPAN.sub(lambda match: " " * len(match[0]), line)


def _heading_text(text: str) -> str:
    """Return the text of a heading as GitHub renders it, roughly."""
    parts = []
    last = 0
    for match in CODE_SPAN.finditer(text):
        parts.append(_plain(text[last : match.start()]))
        parts.append(match[2].strip())
        last = match.end()
    parts.append(_plain(text[last:]))
    return "".join(parts)


def _plain(text: str) -> str:
    """Remove the markup of links, HTML and emphasis from text."""
    text = INLINE_LINK.sub(lambda match: match[1], text)
    text = re.sub(r"<[^>]*>", "", text)
    text = text.replace("*", "")
    return re.sub(r"(?<!\w)_+|_+(?!\w)", "", text)


def slug(text: str) -> str:
    """
    Return the anchor GitHub gives a heading: its text in lower case,
    without characters other than letters, digits, spaces, hyphens and
    underscores, and with spaces replaced by hyphens.
    """
    text = _heading_text(text).strip().lower()
    kept = "".join(c for c in text if c.isalnum() or c in " -_")
    return kept.replace(" ", "-")


def anchors(text: str) -> set[str]:
    """
    Return the anchors of the headings of a Markdown text. A slug that
    repeats an earlier one gets `-1`, `-2` and so on, as on GitHub.
    """
    found: set[str] = set()
    counts: dict[str, int] = {}
    for _, line, fenced in outside_fences(text):
        match = None if fenced else HEADING.match(line)
        if match is None:
            continue
        base = slug(match[2] or "")
        count = counts.get(base, 0)
        counts[base] = count + 1
        found.add(base if count == 0 else f"{base}-{count}")
    return found


def link_targets(text: str) -> Iterator[tuple[int, str]]:
    """
    Yield the line and target of each inline link, image and link
    definition of a Markdown text, outside code blocks and code spans.
    """
    for number, line, fenced in outside_fences(text):
        if fenced:
            continue
        definition = DEFINITION.match(line)
        if definition:
            yield number, definition[2]
            continue
        for match in INLINE_LINK.finditer(_blank_code(line)):
            yield number, match[2]


def broken_links(
    root: Path, path: str, text: str, tracked: set[str]
) -> list[Problem]:
    """
    Return a problem for each relative link of a Markdown file that names
    no tracked file or directory, or an anchor that no heading has.
    """
    directories = {"."} | {
        "/".join(parts[:end])
        for parts in (name.split("/") for name in tracked)
        for end in range(1, len(parts))
    }
    problems = []
    cache: dict[str, set[str]] = {}
    for number, target in link_targets(text):
        if not target or SCHEME.match(target) or target.startswith("//"):
            continue
        location, _, fragment = target.partition("#")
        location = unquote(location)
        if not location:
            name = path
        else:
            base = "" if location.startswith("/") else posixpath.dirname(path)
            name = posixpath.normpath(
                posixpath.join(base, location.lstrip("/"))
            )
            if name not in tracked and name not in directories:
                problems.append(
                    Problem(path, number, f"link to {target}: no such file")
                )
                continue
        if not fragment or not name.endswith(".md") or name not in tracked:
            continue
        if name not in cache:
            content = text if name == path else read_text(root / name)
            cache[name] = anchors(content or "")
        if unquote(fragment).lower() not in cache[name]:
            problems.append(
                Problem(
                    path,
                    number,
                    f"link to {target}: no heading of {name} has the "
                    f"anchor #{fragment}",
                )
            )
    return problems


def check(root: Path) -> list[Problem]:
    """Return every problem of the files git tracks below `root`."""
    names = tracked_files(root)
    tracked = set(names)
    problems = []
    for name in names:
        path = root / name
        if not path.is_file() or path.is_symlink():
            continue
        text = read_text(path)
        if text is None:
            continue
        problems += em_dashes(name, text)
        if name.endswith(".md"):
            problems += wrapped_lines(name, text)
            problems += broken_links(root, name, text, tracked)
    return problems


def main(arguments: list[str]) -> int:
    """Check the repository and print its problems."""
    default = Path(__file__).resolve().parents[1]
    root = Path(arguments[0]) if arguments else default
    problems = check(root)
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problems", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
