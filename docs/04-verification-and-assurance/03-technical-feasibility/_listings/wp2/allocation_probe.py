"""Disposable EXP-04 mechanism probe. Inputs are prevalidated observations,
not a source scanner; never run it on real documentation.
"""

import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path

from filelock import FileLock


@dataclass(frozen=True)
class Request:
    path: str
    start: int
    end: int
    identifier: bytes


def parts(identifier):
    match = re.fullmatch(
        rb"([A-Za-z0-9]+(?:[-_:][A-Za-z0-9]+)*?[-_:]?)([0-9]+)", identifier
    )
    if not match or not re.search(rb"[A-Za-z]", match[1]):
        raise ValueError(f"not numbered: {identifier!r}")
    prefix, digits = match.groups()
    return tuple(re.split(rb"[-_:]", prefix.rstrip(b"-_:"))), prefix, digits


def plan(snapshots, requests, occupied):
    """Occupied includes recognized unresolved slots and external definitions."""
    slots, widths = {}, {}
    for identifier in occupied:
        family, _, digits = parts(identifier)
        number = int(digits)
        if not number:
            raise ValueError("occupied slot is zero")
        slots[family] = max(slots.get(family, 0), number)
        widths[family] = max(widths.get(family, 0), len(digits))
    patches = {}
    for request in sorted(requests, key=lambda r: (r.path, r.start)):
        family, prefix, digits = parts(request.identifier)
        if (
            int(digits)
            or snapshots[request.path][request.start : request.end]
            != request.identifier
        ):
            raise ValueError("invalid or stale request")
        prior = patches.setdefault(request.path, [])
        if (
            request.start < 0
            or request.end > len(snapshots[request.path])
            or (prior and request.start < prior[-1][1])
        ):
            raise ValueError("invalid or overlapping span")
        number = slots.get(family, 0) + 1
        slots[family] = number
        width = max(widths.get(family, 0), len(digits), len(str(number)))
        widths[family] = width
        prior.append(
            (request.start, request.end, prefix + str(number).zfill(width).encode())
        )
    updated = {}
    for path, spans in patches.items():
        data = snapshots[path]
        for start, end, replacement in reversed(spans):
            data = data[:start] + replacement + data[end:]
        updated[path] = data
    return updated


def safe_path(root, relative):
    path = root / relative
    if Path(relative).is_absolute() or ".." in Path(relative).parts:
        raise ValueError("unsafe path")
    if any(
        p.is_symlink() for p in (path, *path.parents) if p != root and root in p.parents
    ):
        raise ValueError("symlink not supported")
    if not path.resolve().is_relative_to(root):
        raise ValueError("outside root")
    return path


class PartialWriteError(RuntimeError):
    def __init__(self, completed):
        self.completed = tuple(completed)
        super().__init__(f"write failed; completed: {self.completed}")


def apply(root, snapshots, requests, occupied, *, dry_run=False, replace=os.replace):
    root = root.resolve()
    with FileLock(str(root / ".experimental-allocation.lock"), timeout=0):
        for relative, expected in snapshots.items():
            if safe_path(root, relative).read_bytes() != expected:
                raise ValueError("stale corpus")
        updated = plan(snapshots, requests, occupied)
        if dry_run:
            return updated
        completed = []
        for relative, data in updated.items():
            path = safe_path(root, relative)
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(
                    dir=path.parent, delete=False
                ) as handle:
                    temporary = Path(handle.name)
                    handle.write(data)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.chmod(temporary, path.stat().st_mode & 0o777)
                if path.read_bytes() != snapshots[relative]:
                    raise ValueError("stale file")
                replace(temporary, path)
                completed.append(relative)
            except Exception as exc:
                raise PartialWriteError(completed) from exc
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
        return updated
