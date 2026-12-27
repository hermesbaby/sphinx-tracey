"""Allocate numbers and edit exactly the pending tokens (DD-04, DD-05).

This is the only module that writes to authored sources (REQ-012, REQ-013,
REQ-041). There is no central number service: independent branches can allocate
the same number, which the next build of the merged sources reports (RSK-008).
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import shutil
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import NamedTuple

from .model import Definition, Model
from .syntax import MAX_DIGITS, parse_identifier


class AllocationError(Exception):
    """Nothing or only a part of the plan was written."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class Assignment(NamedTuple):
    """A pending definition and its new identifier."""

    definition: Definition
    id: str


def plan(model: Model, srcdir: Path, root: Path) -> list[Assignment]:
    """Assign the next numbers in the order of paths and positions (REQ-010, REQ-011)."""
    slots = {family: max(numbers) for family, numbers in model.slots.items()}
    widths = dict(model.widths)
    result = []
    pending = []
    physical_root = Path(os.path.realpath(root))
    for item in model.pending:
        if item.span is None:
            raise AllocationError(
                "allocation_conflict",
                f"{item.location}: the exact position of {item.id} is unknown; move the "
                "definition out of the enclosing directive",
            )
        path = _resolve(srcdir, item.location.path, physical_root)
        pending.append(
            (os.path.normcase(path.relative_to(physical_root).as_posix()), item)
        )
    for _, item in sorted(pending, key=lambda entry: (entry[0], entry[1].span.start)):
        identifier = parse_identifier(item.id)
        family = identifier.family
        number = slots.get(family, 0) + 1
        width = max(widths.get(family, 0), identifier.width, len(str(number)))
        if width > MAX_DIGITS:
            raise AllocationError(
                "allocation_exhausted",
                f"{item.location}: family {family} exceeds the {MAX_DIGITS}-digit "
                "suffix limit; nothing was changed",
            )
        slots[family], widths[family] = number, width
        result.append(Assignment(item, identifier.with_number(number, width)))
    return result


def apply(
    assignments: list[Assignment],
    srcdir: Path,
    digests: Mapping[str, str],
    root: Path,
    dry_run: bool = False,
) -> list[Path]:
    """Replace the tokens file by file and return the changed files.

    Every single file is replaced atomically, a set of files is not. All
    checks precede the first write; an error reports the completed files.
    Dry-run performs the same preflight but never writes.
    """
    edits: dict[Path, list[Assignment]] = {}
    for item in assignments:
        path = _resolve(srcdir, item.definition.location.path, root)
        edits.setdefault(path, []).append(item)
    for name, digest in digests.items():
        path = Path(os.path.realpath(srcdir / name))
        if _digest(_read(path)) != digest:
            raise AllocationError(
                "allocation_conflict", f"{name} changed while it was read; run it again"
            )
    contents = {path: _replace(_read(path), items) for path, items in edits.items()}
    if dry_run:
        return []
    done: list[Path] = []
    for path, items in edits.items():
        digest = digests[items[0].definition.location.path]
        try:
            _write(path, contents[path], digest)
        except (OSError, AllocationError) as exc:
            completed = ", ".join(map(str, done)) or "none"
            raise AllocationError(
                "allocation_write_failed",
                f"cannot write {path}: {exc}; completed files: {completed}",
            ) from exc
        done.append(path)
    return done


def _resolve(srcdir: Path, name: str, root: Path) -> Path:
    """Follow links, but never out of the project."""
    path = Path(os.path.realpath(srcdir / name))
    if not path.is_relative_to(os.path.realpath(root)):
        raise AllocationError(
            "allocation_conflict", f"{name} is outside of {root} and is not edited"
        )
    return path


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as exc:
        raise AllocationError(
            "allocation_conflict", f"cannot read {path}: {exc}"
        ) from exc


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _replace(data: bytes, items: list[Assignment]) -> bytes:
    for item in sorted(items, key=lambda i: i.definition.span, reverse=True):
        start, end = item.definition.span
        encoding = (
            item.definition.marker_range.encoding
            if item.definition.marker_range
            else "utf-8"
        )
        if data[start:end] != ("^" + item.definition.id).encode(encoding):
            raise AllocationError(
                "allocation_conflict", f"{item.definition.location}: unexpected content"
            )
        data = data[:start] + ("^" + item.id).encode(encoding) + data[end:]
    return data


def _write(path: Path, data: bytes, digest: str) -> None:
    descriptor, name = tempfile.mkstemp(
        prefix=".tracey-", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        shutil.copymode(path, name)
        if _digest(path.read_bytes()) != digest:
            raise AllocationError(
                "allocation_conflict", "it was changed by another program"
            )
        os.replace(name, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(name)
        raise
