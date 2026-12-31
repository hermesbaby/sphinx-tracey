"""Validate the releases of the VS Code extension (REQ-073, ADR-028).

The extension uses the ChronVer profile of the Python package with its own tags
``vscode-vYYYY.MM.DD.i``. The marketplace accepts only three numbers, so the
version combines month and day: ``vscode-v2027.01.05.2`` becomes ``2027.105.2``::

    python tools/vscode_release.py validate TAG --main origin/main
    python tools/vscode_release.py notes TAG
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chronver

PREFIX = "vscode-"
EXTENSION = Path("editors/vscode")
IDENTITY = {"publisher": "hermesbaby", "name": "tracey"}
#: The sources never contain a real version; the release tag is the authority.
DEVELOPMENT = "0.0.0"


def marketplace_version(release: chronver.Release) -> str:
    """Combine month and day; the order of the versions follows the calendar."""
    date = release.date
    return f"{date.year}.{date.month * 100 + date.day}.{release.counter}"


def check_sources(root: Path) -> None:
    """Require the published identity and no manually maintained version."""
    directory = root / EXTENSION
    package = json.loads((directory / "package.json").read_text(encoding="utf-8"))
    if {key: package[key] for key in IDENTITY} != IDENTITY:
        raise chronver.ChronVerError("the extension has another publisher or name")
    if package["version"] != DEVELOPMENT:
        raise chronver.ChronVerError(
            f"package.json must have the version {DEVELOPMENT}; the tag determines it"
        )


def validate(tag: str, main: str, root: Path = chronver.ROOT) -> str:
    """Fail closed unless *tag* is a valid release on *main*; return its version."""
    release = chronver.validate_release(tag, main, root, PREFIX)
    check_sources(root)
    return marketplace_version(release)


def notes(tag: str, root: Path = chronver.ROOT) -> str:
    """List the changes of the extension since its previous release."""
    try:
        tags = chronver.git("tag", "--list", cwd=root).splitlines()
        current = chronver.Release.parse(tag.removeprefix(PREFIX))
        earlier = [
            release
            for release in chronver.releases(chronver.without_prefix(tags, PREFIX))
            if release.counter < current.counter
        ]
        start = [f"^{PREFIX}{earlier[-1].tag}"] if earlier else []
        changes = chronver.git(
            *("log", "--no-merges", "--format=- %s", *start, tag, "--"),
            str(EXTENSION),
            cwd=root,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise chronver.ChronVerError(f"cannot list the changes: {exc}") from exc
    return changes or "- No changes of the extension itself."


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("validate", help="validate a tag, print the version")
    check.add_argument("tag")
    check.add_argument("--main", default="origin/main")
    commands.add_parser("notes", help="print the release notes").add_argument("tag")
    args = parser.parse_args(argv)
    try:
        if args.command == "notes":
            print(notes(args.tag))
        else:
            print(validate(args.tag, args.main))
    except chronver.ChronVerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
