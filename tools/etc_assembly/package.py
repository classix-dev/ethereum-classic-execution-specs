"""The reproducible fixtures tarball."""

from __future__ import annotations

import gzip
import hashlib
import os
import tarfile
from pathlib import Path

from .layout import AssemblyError


def package(fixtures: Path, output: Path) -> tuple[Path, Path]:
    """
    Write `fixtures.tar.gz` and its `.sha256` into `output`.

    The archive holds the directory `fixtures/` with the files under
    `fixtures` except its top-level `.meta/` (the fill report, which differs
    between runs). The same files always give the same bytes: entries are
    sorted by path, with time 0, owner 0 and no owner names, files with mode
    0644 and directories with 0755, and the gzip header has no time and no
    file name.
    """
    if not fixtures.is_dir():
        raise AssemblyError(f"{fixtures} is not a directory")
    entries: list[tuple[str, Path]] = [("fixtures", fixtures)]
    for directory, names, files in os.walk(fixtures):
        base = Path(directory)
        if base == fixtures and ".meta" in names:
            names.remove(".meta")
        for name in names + files:
            path = base / name
            if path.is_symlink():
                raise AssemblyError(f"{path} is a symbolic link")
            relative = path.relative_to(fixtures).as_posix()
            entries.append((f"fixtures/{relative}", path))
    entries.sort(key=lambda entry: entry[0].encode())

    name = "fixtures.tar.gz"
    output.mkdir(parents=True, exist_ok=True)
    tarball = output / name
    with open(tarball, "wb") as raw:
        with gzip.GzipFile(
            filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0
        ) as compressed:
            with tarfile.open(
                fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT
            ) as archive:
                for arcname, path in entries:
                    info = tarfile.TarInfo(arcname)
                    info.mtime = 0
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    if path.is_dir():
                        info.type = tarfile.DIRTYPE
                        info.mode = 0o755
                        archive.addfile(info)
                    else:
                        info.size = path.stat().st_size
                        info.mode = 0o644
                        with open(path, "rb") as content:
                            archive.addfile(info, content)
    digest = hashlib.sha256(tarball.read_bytes()).hexdigest()
    checksum = output / f"{name}.sha256"
    checksum.write_text(f"{digest}  {name}\n")
    return tarball, checksum
