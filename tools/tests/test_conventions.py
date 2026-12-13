"""
Tests of `tools/check_conventions.py`.

Run them with the tools on the path:

    cd .eels
    PYTHONPATH=../tools uv run pytest -c /dev/null ../tools/tests
"""

import subprocess
from pathlib import Path

import pytest
from check_conventions import (
    EM_DASH,
    anchors,
    broken_links,
    check,
    em_dashes,
    main,
    slug,
    wrapped_lines,
)


def lines(problems: list) -> list[int]:
    """Return the line numbers of problems."""
    return [problem.line for problem in problems]


def test_em_dash() -> None:
    """Every line with an em dash is reported, and only those."""
    text = f"One - two.\nThree {EM_DASH} four.\n{EM_DASH}\n"
    assert lines(em_dashes("a.txt", text)) == [2, 3]
    assert em_dashes("a.txt", "En dash \u2013 and hyphen -.\n") == []


@pytest.mark.parametrize(
    "text, wrapped",
    [
        ("One line.\n\nAnother paragraph.\n", []),
        ("A paragraph\nwrapped by hand.\n", [2]),
        ("A paragraph\nwrapped\ntwice.\n", [2, 3]),
        ("- An item\n  wrapped.\n- Another item.\n", [2]),
        ("1. An item.\n2. Another item.\n", []),
        ("1. An item\n   wrapped.\n", [2]),
        ("- An item.\n\n  A second paragraph\n  wrapped.\n", [4]),
        ("A hard break  \nafter it.\n", []),
        ("A hard break\\\nafter it.\n", []),
        ("Text:\n```\ncode\nmore code\n```\n", []),
        ("Text:\n~~~~\ncode\n```\nstill code\n~~~~\nText.\n", []),
        ("1. Step:\n\n   ```\n   code\n   more\n   ```\n", []),
        ("1. Step:\n   ```\n   code\n   ```\n", []),
        ("Text.\n| a | b |\n| --- | --- |\n| 1 | 2 |\n", []),
        ("Text.\n# Heading\nText.\n", []),
        ("Text.\n<details>\n<summary>S</summary>\n", []),
        ("Text.\n> A quote\n> continued.\n", []),
        ("Text.\n---\nText.\n", []),
        ("Text.\n[a]: https://example.org\n[b]: other.md\n", []),
    ],
)
def test_wrapped_lines(text: str, wrapped: list[int]) -> None:
    """
    A line of text that continues a paragraph or list item is reported;
    code blocks, tables, headings, HTML, quotes, rules, link definitions
    and lines after a hard break are not.
    """
    assert lines(wrapped_lines("a.md", text)) == wrapped


@pytest.mark.parametrize(
    "heading, expected",
    [
        ("Add an ommer test", "add-an-ommer-test"),
        ("Updating EELS", "updating-eels"),
        ("The `tools/etc.py` command", "the-toolsetcpy-command"),
        ("Why this format?", "why-this-format"),
        ("Fork 1: the *base* fee", "fork-1-the-base-fee"),
        ("A [link](x.md) and `snake_case`", "a-link-and-snake_case"),
        ("_Emphasis_ here", "emphasis-here"),
    ],
)
def test_slug(heading: str, expected: str) -> None:
    """Slugs follow the rules of GitHub."""
    assert slug(heading) == expected


def test_anchors() -> None:
    """
    Repeated headings get a counter, and headings inside code blocks have
    no anchor.
    """
    text = "# Title\n\n## Notes\n\n```\n# not a heading\n```\n\n## Notes\n"
    assert anchors(text) == {"title", "notes", "notes-1"}


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A git repository with a few tracked files."""
    files = {
        "README.md": "# Read me\n\n## Usage\n\nText.\n",
        "docs/guide.md": "# Guide\n\n## Set up\n",
        "tools/run.py": "print()\n",
    }
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    (tmp_path / "untracked.md").write_text("# Untracked\n")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", *files], cwd=tmp_path, check=True)
    return tmp_path


def test_links(repo: Path) -> None:
    """
    Relative links name tracked files or directories, and anchors name
    headings, in the same file or another Markdown file. External links,
    links in code, and anchors of other files are not checked.
    """
    tracked = {"README.md", "docs/guide.md", "tools/run.py"}
    good = (
        "# Read me\n\n## Usage\n\n"
        "[a](README.md) [b](docs/guide.md#set-up) [c](#usage) "
        "[d](tools/) [e](tools/run.py#L1) [f](https://example.org/x#y) "
        "![g](docs/guide.md) [h](./docs/../README.md#read-me) "
        "[i](mailto:someone@example.org)\n"
        "`[j](missing.md)`\n"
        "```\n[k](missing.md)\n```\n"
        "[l]: docs/guide.md#guide\n"
    )
    assert broken_links(repo, "README.md", good, tracked) == []
    bad = (
        "[a](missing.md)\n"
        "[b](untracked.md)\n"
        "[c](docs/guide.md#usage)\n"
        "[d](#set-up)\n"
        "[e](../../README.md)\n"
        "[f]: docs/missing.md\n"
    )
    assert lines(broken_links(repo, "docs/guide.md", bad, tracked)) == [
        *range(1, 7)
    ]


def test_check(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """
    The check reads the tracked files only, and fails with every problem.
    """
    assert check(repo) == []
    assert main([str(repo)]) == 0
    (repo / "untracked.md").write_text(f"Wrapped\ntext {EM_DASH}.\n")
    assert check(repo) == []
    (repo / "docs" / "guide.md").write_text(
        f"# Guide\n\nWrapped\ntext {EM_DASH} [x](#nowhere).\n"
    )
    assert [str(problem) for problem in check(repo)] == [
        "docs/guide.md:4: em dash (U+2014)",
        "docs/guide.md:4: line continues the paragraph or list item above; "
        "write it as one line",
        "docs/guide.md:4: link to #nowhere: no heading of docs/guide.md has "
        "the anchor #nowhere",
    ]
    assert main([str(repo)]) == 1
    assert "docs/guide.md:4: em dash" in capsys.readouterr().out
