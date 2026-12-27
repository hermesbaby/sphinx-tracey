"""An advisory lock between cooperating processes (REQ-013, REQ-034)."""

from __future__ import annotations

import os
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

if os.name == "nt":
    import msvcrt

    def _acquire(descriptor: int) -> None:
        msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
else:
    import fcntl

    def _acquire(descriptor: int) -> None:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)


class LockTimeout(TimeoutError):
    """Another process holds the lock."""


@contextmanager
def file_lock(path: Path, timeout: float = 60) -> Iterator[None]:
    """Hold an exclusive lock, which the system releases if the process dies."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        deadline = time.monotonic() + timeout
        while True:
            try:
                _acquire(descriptor)
                break
            except OSError as exc:
                if time.monotonic() >= deadline:
                    raise LockTimeout(f"another process holds {path}") from exc
                time.sleep(0.05)
        yield
    finally:
        os.close(descriptor)
