"""
Three-way merge of lines.

`merge` applies to `ours` the changes that lead from `base` to `theirs`.
It is used to adopt, in a symbol that differs from EELS, the change that
EELS made to that symbol between two of its forks. It never guesses: a
change that it cannot apply in only one way is a conflict.
"""

from __future__ import annotations

from difflib import SequenceMatcher

from .errors import AlignError

Opcode = tuple[str, int, int, int, int]


def _changes(base: list[str], other: list[str]) -> list[Opcode]:
    """Return the changes that lead from `base` to `other`."""
    return [
        opcode
        for opcode in SequenceMatcher(
            None, base, other, autojunk=False
        ).get_opcodes()
        if opcode[0] != "equal"
    ]


def _mapping(base: list[str], ours: list[str]) -> dict[int, int]:
    """Map the index of each line of `base` kept by `ours` to its index."""
    mapping: dict[int, int] = {}
    matcher = SequenceMatcher(None, base, ours, autojunk=False)
    for block in matcher.get_matching_blocks():
        for offset in range(block.size):
            mapping[block.a + offset] = block.b + offset
    return mapping


def _region(
    mapping: dict[int, int], i1: int, i2: int, size: int, end: int
) -> tuple[int, int] | None:
    """
    Return the lines of `ours` between the lines that surround the lines
    `i1` to `i2` of `base`, when `ours` has both, and the lines of `base`
    in between that `ours` has are in between there too.
    """
    if i1 > 0 and i1 - 1 not in mapping:
        return None
    if i2 < size and i2 not in mapping:
        return None
    start = mapping[i1 - 1] + 1 if i1 > 0 else 0
    stop = mapping[i2] if i2 < size else end
    inside = [mapping[i] for i in range(i1, i2) if i in mapping]
    if start > stop or any(not start <= i < stop for i in inside):
        return None
    return start, stop


def _has_at_edge(
    at: int, k1: int, k2: int, lines: list[str], inserted: list[str]
) -> bool:
    """
    Whether `lines`, which `ours` has in place of the lines `k1` to `k2`
    of `base`, have `inserted` at the edge where the insertion at `at` is.
    """
    size = len(inserted)
    return (at == k1 and lines[:size] == inserted) or (
        at == k2 and lines[len(lines) - size :] == inserted
    )


def _touch_problem(
    at: int, touched: list[tuple[int, int, list[str]]], inserted: list[str]
) -> str:
    """
    Return why an insertion at `at` that touches the changes `touched` of
    `ours` has no single place, or an empty text if it has one.
    """
    # Changes of `ours` are apart by at least one line of `base`, so an
    # insertion touches one change at most.
    ((k1, k2, lines),) = touched
    if k1 == k2:
        return "both insert different lines at the same place"
    if k1 < at < k2:
        return "a line is inserted into lines that ours changed"
    if set(inserted) & set(lines):
        return "an inserted line is next to lines of ours that have it"
    return ""


def _line(base: list[str], index: int) -> str:
    return base[min(index, len(base) - 1)].strip()


def merge(
    base: list[str],
    ours: list[str],
    theirs: list[str],
    take_theirs: bool = False,
) -> list[str]:
    """
    Return `ours` with the changes from `base` to `theirs` applied.

    A change replaces, removes or inserts a run of lines. A change that
    `ours` already made, the same lines at the same place, is applied
    already and leaves `ours` as it is.

    An insertion that touches a change of `ours`, that is, its place is
    at the start, at the end or inside the lines of `base` that `ours`
    replaced, removed or inserted at, is applied already when the lines
    `ours` put there have the inserted lines at the edge where the
    insertion is: as their first lines when it is at the start, as their
    last lines when it is at the end. So `ours` replacing `return 1` with
    `charge()` and `return 2`, and `theirs` inserting `charge()` before
    `return 1`, leaves `ours` as it is. Otherwise it is a conflict when
    it is inside those lines, when `ours` inserted other lines at the
    same place, or when `ours` put there one of the inserted lines in
    another position: it might be the same change. An insertion at the
    start or the end of lines that `ours` replaced or removed, sharing no
    line with them, stays on its side of them.

    Otherwise an insertion goes after the line that precedes it in
    `base`, or, when `ours` does not have that line, before the line that
    follows it; one of them must be in `ours`. The lines a change replaces
    must be in `ours` unchanged and contiguous. A removal removes the
    lines that `ours` kept, which must be contiguous; the lines `ours`
    removed are removed already, and a line that `ours` replaced is a
    conflict.

    A replacement of lines that `ours` has none of is a conflict, unless
    `take_theirs` is set and `ours` has the lines around them: then the
    lines of `ours` between those are replaced.

    Last, a line that a change of `theirs` adds must not be in the result
    more times than in `ours` or in `theirs`: more would mean that the
    same line was added twice, by `ours` and by `theirs`, at places that
    do not touch, and which of the two to keep is not known. Anything
    else is a conflict and fails, as does a `theirs` equal to `base`.
    """
    changes = _changes(base, theirs)
    if not changes:
        raise AlignError("the two forks do not differ")
    own = _changes(base, ours)
    done = {(i1, i2, tuple(ours[j1:j2])) for _, i1, i2, j1, j2 in own}
    replaced = {
        i
        for tag, i1, i2, _, _ in own
        if tag == "replace"
        for i in range(i1, i2)
    }
    mapping = _mapping(base, ours)
    result = list(ours)
    # From the end, so that earlier indexes stay valid.
    for _, i1, i2, j1, j2 in reversed(changes):
        if (i1, i2, tuple(theirs[j1:j2])) in done:
            continue
        if i1 == i2:
            touched = [
                (k1, k2, ours[l1:l2])
                for _, k1, k2, l1, l2 in own
                if k1 <= i1 <= k2
            ]
            if touched:
                inserted = theirs[j1:j2]
                if any(
                    _has_at_edge(i1, k1, k2, lines, inserted)
                    for k1, k2, lines in touched
                ):
                    continue
                problem = _touch_problem(i1, touched, inserted)
                if problem:
                    raise AlignError(
                        f"conflict: {problem}: "
                        + _line(base, i1 - 1 if i1 else 0)
                    )
            if i1 > 0 and i1 - 1 in mapping:
                at = mapping[i1 - 1] + 1
            elif i1 in mapping:
                at = mapping[i1]
            else:
                raise AlignError(
                    "conflict: the lines around an inserted line are "
                    "changed: " + _line(base, i1 - 1 if i1 else 0)
                )
            result[at:at] = theirs[j1:j2]
            continue
        if j1 == j2:
            changed = [i for i in range(i1, i2) if i in replaced]
            if changed:
                raise AlignError(
                    "conflict: a removed line is changed: "
                    + base[changed[0]].strip()
                )
            kept = [mapping[i] for i in range(i1, i2) if i in mapping]
            if kept != list(
                range(kept[0], kept[0] + len(kept)) if kept else []
            ):
                raise AlignError(
                    "conflict: lines are inserted between removed lines: "
                    + base[i1].strip()
                )
            if kept:
                del result[kept[0] : kept[-1] + 1]
            continue
        indexes = [mapping.get(i) for i in range(i1, i2)]
        first = indexes[0]
        if first is None or indexes != list(range(first, first + i2 - i1)):
            region = _region(mapping, i1, i2, len(base), len(ours))
            if take_theirs and region is not None:
                result[region[0] : region[1]] = theirs[j1:j2]
                continue
            raise AlignError(
                "conflict: a changed line is already changed: "
                + base[i1].strip()
            )
        result[first : first + i2 - i1] = theirs[j1:j2]
    for _, _, _, j1, j2 in changes:
        for line in theirs[j1:j2]:
            if result.count(line) > max(ours.count(line), theirs.count(line)):
                raise AlignError(
                    "conflict: a line both forks add would be there twice: "
                    + line.strip()
                )
    return result
