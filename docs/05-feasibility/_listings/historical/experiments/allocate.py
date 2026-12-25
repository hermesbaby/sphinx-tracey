"""Linux watcher fixture only. One eligible definition per plain source line."""

import fcntl
import os
import re
import sys
import tempfile
from pathlib import Path

pending = re.compile(rb"(?m)^#\{REQ-?\}(?= |\r?$)")


def allocate(root, before=lambda p: None):
    lock = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        snapshots = {}
        for p in sorted(root.glob("*.md")):
            if p.is_symlink():
                raise ValueError("symlink " + p.name)
            snapshots[p] = p.read_bytes()
        n = max(
            [
                int(i)
                for data in snapshots.values()
                for i in re.findall(rb"#\{?REQ-(\d+)", data)
            ],
            default=0,
        )

        def number(m):
            nonlocal n
            n += 1
            return f"#{{REQ-{n:03d}}}".encode()

        plan = {p: pending.sub(number, data) for p, data in snapshots.items()}
        done = []
        for p, data in plan.items():
            if data == snapshots[p]:
                continue
            before(p)
            if not p.stat().st_mode & 0o222:
                raise PermissionError(f"read-only {p.name}, committed {done}")
            with tempfile.NamedTemporaryFile(dir=root, delete=False) as f:
                tmp = Path(f.name)
                f.write(data)
            try:
                tmp.chmod(p.stat().st_mode)
                if set(root.glob("*.md")) != snapshots.keys():
                    raise ValueError(f"corpus changed, committed {done}")
                for q, old in snapshots.items():
                    if q.is_symlink() or q.read_bytes() != old:
                        raise ValueError(f"conflict {q.name}, committed {done}")
                os.replace(tmp, p)
                snapshots[p] = data
                done.append(p.name)
            finally:
                tmp.unlink(missing_ok=True)
        return done
    finally:
        os.close(lock)


if __name__ == "__main__":
    print("allocated", allocate(Path(sys.argv[1])))
