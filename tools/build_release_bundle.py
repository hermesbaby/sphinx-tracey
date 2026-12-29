"""Build and smoke-test the exact files that publication may receive (TST-30)."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path


def build(version: str, root: Path) -> None:
    dist = root / "dist"
    if dist.exists() and any(dist.iterdir()):
        raise ValueError("release build requires an empty distribution directory")
    subprocess.run(["uv", "build"], cwd=root, check=True)
    subprocess.run(
        [
            sys.executable,
            str(root / "tools/check_installed_distributions.py"),
            str(dist),
            "--expected-version",
            version,
        ],
        cwd=root,
        check=True,
    )
    names = (
        f"sphinx_tracey-{version}-py3-none-any.whl",
        f"sphinx_tracey-{version}.tar.gz",
    )
    if {p.name for p in dist.iterdir()} - {".gitignore"} != set(names):
        raise ValueError("unexpected distribution filename")
    # Include the exact tested read-only control checker for a second
    # preflight after the protected environment's approval, without checkout.
    control = "check_release_controls.py"
    shutil.copyfile(root / "tools" / control, dist / control)
    manifest = "".join(
        f"{hashlib.sha256((dist / name).read_bytes()).hexdigest()}  {name}\n"
        for name in (*names, control)
    )
    (dist / "SHA256SUMS").write_text(manifest, encoding="ascii", newline="\n")
    print(manifest, end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    args = parser.parse_args()
    build(args.version, Path(__file__).resolve().parents[1])


if __name__ == "__main__":
    main()
