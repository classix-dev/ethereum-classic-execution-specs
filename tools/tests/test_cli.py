"""The command line of `tools/etc.py`: what it adds and passes on."""

from pathlib import Path

import pytest
from etc_assembly import cli
from etc_assembly.layout import CHAIN_ID


def test_with_chain_id() -> None:
    """The ETC chain identifier is added unless one is given."""
    assert cli.with_chain_id(["a"]) == ["--chain-id", str(CHAIN_ID), "a"]
    for given in (["--chain-id", "1", "a"], ["a", "--chain-id=1"]):
        assert cli.with_chain_id(given) == given


def test_validate_command(tmp_path: Path) -> None:
    """
    The fixtures directory is resolved in the current directory, and its
    `blockchain_tests` is imported when it has one.
    """
    command = cli.validate_command(str(tmp_path), ["-n", "2"])
    assert command[-3:] == ["-n", "2", str(tmp_path.resolve())]
    (tmp_path / "blockchain_tests").mkdir()
    command = cli.validate_command(str(tmp_path), [])
    assert command[-1] == str(tmp_path.resolve() / "blockchain_tests")


def test_passed_through_commands(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """
    A leading `--copy` is taken by the tool, the rest is passed on, and
    `run` and `validate` need arguments.
    """
    calls: list[tuple[str, object]] = []

    def assemble(copy: bool) -> None:
        calls.append(("assemble", copy))

    def run_in_eels(
        command: list[str], env: dict[str, str] | None = None
    ) -> int:
        calls.append(("run", command))
        assert env is None or "PYTHONPATH" in env
        return 0

    monkeypatch.setattr(cli, "assemble", assemble)
    monkeypatch.setattr(cli, "run_in_eels", run_in_eels)
    assert cli.main(["run", "--copy", "uv", "run", "x"]) == 0
    assert calls == [("assemble", True), ("run", ["uv", "run", "x"])]
    calls.clear()
    assert cli.main(["fill", "--fork", "Spiral"]) == 0
    assert calls == [
        ("assemble", False),
        ("run", ["uv", "run", "fill", "--chain-id", "61", "--fork", "Spiral"]),
    ]
    calls.clear()
    for command in ("run", "validate"):
        assert cli.main([command, "--copy"]) == 2
        assert f"error: {command} needs arguments" in capsys.readouterr().err
    assert calls == []


def test_shards_of_a_missing_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A list of tests that cannot be read is an error, not a traceback."""
    assert cli.main(["shards", str(tmp_path / "none.txt")]) == 1
    assert "error: cannot read" in capsys.readouterr().err
