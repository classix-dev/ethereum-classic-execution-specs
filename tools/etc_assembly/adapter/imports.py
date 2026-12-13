"""Imports of the copied upstream files."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from ..layout import AssemblyError, Layout
from .source import Edit, offset, offsets, replace, top_level_names

IMPORT_HEAD = re.compile(r"from\s+(\.+)\s*([\w.]*)\s+import\b")
ABSOLUTE_IMPORT_HEAD = re.compile(r"from\s+([\w.]+)\s+import\b")


def resolve_outside_imports(
    layout: Layout, path: Path, upstream_rel: str, where: str
) -> None:
    """
    Make relative imports that leave the copied suite absolute.

    `upstream_rel` is the path of the file in the checkout. A relative
    import whose module lies inside the copied suite keeps working in the
    copy and is left alone. One whose module lies outside would name a
    module that the copy does not have, so it names the upstream module
    from `tests.` instead, which must exist.
    """
    text = path.read_text()
    suite = Path(where).parts
    package = Path(upstream_rel).parent.parts
    starts = offsets(text)
    edits: list[Edit] = []
    for node in ast.walk(ast.parse(text)):
        if not isinstance(node, ast.ImportFrom) or not node.level:
            continue
        if node.level - 1 >= len(package):
            raise AssemblyError(
                f"{where}: {upstream_rel} line {node.lineno} imports from "
                "above tests/"
            )
        module = package[: len(package) - (node.level - 1)]
        if node.module:
            module += tuple(node.module.split("."))
        inside = (layout.eels / where).is_dir() and module[
            : len(suite)
        ] == suite
        if inside:
            continue
        found = layout.eels.joinpath(*module)
        if not (found.with_suffix(".py").is_file() or found.is_dir()):
            raise AssemblyError(
                f"{where}: {upstream_rel} line {node.lineno} imports "
                f"{'.'.join(module)}, which does not exist upstream"
            )
        start = offset(text, starts, node.lineno, node.col_offset)
        head = IMPORT_HEAD.match(text, start)
        if head is None:
            raise AssemblyError(
                f"{where}: {upstream_rel} line {node.lineno}: the import "
                "is not written as `from .module import`"
            )
        edits.append((start, head.end(), f"from {'.'.join(module)} import"))
    if edits:
        path.write_text(replace(text, edits))


def redirect_imports(
    layout: Layout, files: list[Path], module: str, target: Path, where: str
) -> None:
    """
    Make the imports from the upstream `module` in `files` import from
    `target`, a file of this repository added to the copy, which must
    define every name they import. At least one import must be found.
    """
    replacement = ".".join(
        target.relative_to(layout.eels).with_suffix("").parts
    )
    defined = top_level_names(ast.parse(target.read_text()))
    found = 0
    for path in files:
        text = path.read_text()
        starts = offsets(text)
        edits: list[Edit] = []
        for node in ast.walk(ast.parse(text)):
            if not (
                isinstance(node, ast.ImportFrom)
                and not node.level
                and node.module == module
            ):
                continue
            missing = sorted({alias.name for alias in node.names} - defined)
            if missing:
                raise AssemblyError(
                    f"{where}: {path.name} imports {missing} from {module}, "
                    f"which {target.name} does not define"
                )
            start = offset(text, starts, node.lineno, node.col_offset)
            head = ABSOLUTE_IMPORT_HEAD.match(text, start)
            if head is None or head.group(1) != module:
                raise AssemblyError(
                    f"{where}: {path.name} line {node.lineno}: the import "
                    f"is not written as `from {module} import`"
                )
            edits.append((start, head.end(), f"from {replacement} import"))
        if edits:
            path.write_text(replace(text, edits))
            found += len(edits)
    if not found:
        raise AssemblyError(
            f"{where}: no file imports from {module}; the redirect is stale"
        )
