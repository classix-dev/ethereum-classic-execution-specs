"""The fixtures tarball of `tools/etc.py package` is reproducible."""

import gzip
import os
import tarfile
from pathlib import Path

from etc_assembly.package import package


def make_tree(root: Path, mtime: int, mode: int) -> None:
    """Write a small fixtures tree with the given times and modes."""
    (root / "state_tests" / "a").mkdir(parents=True)
    (root / ".meta").mkdir()
    (root / "state_tests" / "a" / "one.json").write_text("{}")
    (root / "state_tests" / "two.json").write_text("[1]")
    (root / "eels.toml").write_text("commit = 'x'\n")
    (root / ".meta" / "index.json").write_text(str(mtime))
    for path in sorted(root.rglob("*")):
        path.chmod(mode | (0o111 if path.is_dir() else 0))
        os.utime(path, (mtime, mtime))


def test_package_is_reproducible_and_leaves_out_meta(tmp_path: Path) -> None:
    """Different times and modes on disk give the same bytes."""
    make_tree(tmp_path / "one", 1_000_000_000, 0o600)
    make_tree(tmp_path / "two", 1_700_000_000, 0o666)
    first, first_sum = package(tmp_path / "one", tmp_path / "a")
    second, second_sum = package(tmp_path / "two", tmp_path / "b")

    assert first.name == "fixtures.tar.gz"
    assert first.read_bytes() == second.read_bytes()
    assert first_sum.read_text() == second_sum.read_text()
    assert first_sum.read_text().endswith("  fixtures.tar.gz\n")

    with tarfile.open(first) as archive:
        members = archive.getmembers()
    names = [member.name for member in members]
    assert names == sorted(names)
    assert names[0] == "fixtures"
    assert "fixtures/state_tests/a/one.json" in names
    assert not any(".meta" in name for name in names)
    for member in members:
        assert (member.mtime, member.uid, member.gid) == (0, 0, 0)
        assert (member.uname, member.gname) == ("", "")
        assert member.mode == (0o755 if member.isdir() else 0o644)
        assert not member.pax_headers

    raw = first.read_bytes()
    assert raw[4:8] == bytes(4)  # no gzip time
    assert raw[3] == 0  # no stored file name
    assert gzip.decompress(raw)
