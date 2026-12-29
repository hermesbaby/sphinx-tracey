"""Exercise a release-tag build in a disposable, disconnected clone (TST-30)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# This synthetic historical date is never pushed to a remote.
TAG = "v2000.01.01.1"


def run(*args, cwd, capture=False, expect=0):
    result = subprocess.run(
        [str(arg) for arg in args],
        cwd=cwd,
        check=False,
        text=True,
        stdout=subprocess.PIPE if capture else None,
    )
    if result.returncode != expect:
        raise RuntimeError(f"{args[0]} returned {result.returncode}, expected {expect}")
    return result.stdout.strip() if capture else None


def main():
    with tempfile.TemporaryDirectory(prefix="tracey-release-dry-run-") as temp:
        clone = Path(temp) / "checkout"
        run("git", "clone", "--no-local", "--no-tags", ROOT, clone, cwd=Path(temp))
        run(
            "git",
            "checkout",
            "--detach",
            run("git", "rev-parse", "HEAD", cwd=ROOT, capture=True),
            cwd=clone,
        )
        run("git", "remote", "remove", "origin", cwd=clone)
        assert not run("git", "remote", cwd=clone, capture=True)
        run("git", "branch", "dry-run-main", cwd=clone)
        validate = [
            sys.executable,
            clone / "tools/chronver.py",
            "validate",
            TAG,
            "--main",
            "dry-run-main",
        ]
        # An untagged commit cannot enter the tagged build.
        run(*validate, cwd=clone, expect=1)
        run("git", "tag", TAG, cwd=clone)
        version = run(*validate, cwd=clone, capture=True)
        assert version == "2000.1.1.1"
        run(sys.executable, clone / "tools/build_release_bundle.py", version, cwd=clone)
        dist = clone / "dist"
        run("sha256sum", "--check", "--strict", "SHA256SUMS", cwd=dist)
        # A corrupt file must not survive the publication integrity check.
        wheel = next(dist.glob("*.whl"))
        with wheel.open("ab") as handle:
            handle.write(b"corruption control")
        run("sha256sum", "--check", "--strict", "SHA256SUMS", cwd=dist, expect=1)
        print(
            "Release dry run passed; isolated synthetic tag and artifacts discarded; no publication."
        )


if __name__ == "__main__":
    main()
