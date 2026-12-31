"""Validate the releases of the VS Code extension (REQ-073, ADR-028).

A tag ``vscode-vX.Y.Z`` releases the version that ``editors/vscode`` declares.
These tags are independent of the ChronVer tags of the Python package::

    python tools/vscode_release.py validate TAG --main origin/main
    python tools/vscode_release.py notes
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTENSION = Path("editors/vscode")
IDENTITY = ("hermesbaby", "tracey")
NUMBER = r"(0|[1-9][0-9]*)"
VERSION = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}")
PREFIX = "vscode-v"


class ReleaseError(ValueError):
    """The tag or the extension does not permit a release."""


def parse(version: str) -> tuple[int, ...]:
    match = VERSION.fullmatch(version)
    if match is None:
        raise ReleaseError(f"{version!r} is no version of the form X.Y.Z")
    return tuple(map(int, match.groups()))


def is_preview(version: str) -> bool:
    """An odd minor version is a preview, like the package script decides."""
    return parse(version)[1] % 2 == 1


def declared_version(root: Path) -> str:
    """Return the version of the extension if all its files agree on it."""
    directory = root / EXTENSION
    package = json.loads((directory / "package.json").read_text(encoding="utf-8"))
    lock = json.loads((directory / "package-lock.json").read_text(encoding="utf-8"))
    if (package["publisher"], package["name"]) != IDENTITY:
        raise ReleaseError("the extension has another publisher or name")
    version = package["version"]
    parse(version)
    if {lock["version"], lock["packages"][""]["version"]} != {version}:
        raise ReleaseError(f"package-lock.json does not have the version {version}")
    return version


def notes(root: Path, version: str) -> str:
    """Return the section of the changelog for *version*."""
    text = (root / EXTENSION / "CHANGELOG.md").read_text(encoding="utf-8")
    sections = re.split(r"^## +(.+?) *$", text, flags=re.MULTILINE)[1:]
    found = [
        body.strip()
        for title, body in zip(sections[::2], sections[1::2], strict=True)
        if title == version
    ]
    if len(found) != 1 or not found[0]:
        raise ReleaseError(f"CHANGELOG.md does not describe the version {version}")
    return found[0]


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout.strip()


def validate(tag: str, main: str, root: Path = ROOT) -> str:
    """Fail closed unless *tag* releases the checked-out extension on *main*."""
    if not tag.startswith(PREFIX):
        raise ReleaseError(f"{tag!r} does not begin with {PREFIX!r}")
    version = tag.removeprefix(PREFIX)
    parse(version)
    if declared_version(root) != version:
        raise ReleaseError(f"{tag} does not match the version of the extension")
    notes(root, version)
    try:
        if git("rev-parse", "--is-shallow-repository", cwd=root) != "false":
            raise ReleaseError("history is incomplete (shallow clone)")
        tags = git("tag", "--list", f"{PREFIX}*", cwd=root).splitlines()
        commit = git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}", cwd=root)
        head = git("rev-parse", "--verify", "HEAD", cwd=root)
        git("rev-parse", "--verify", f"{main}^{{commit}}", cwd=root)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ReleaseError(f"cannot verify {tag}: {exc}") from exc
    if commit != head:
        raise ReleaseError(f"{tag} is not the checked-out commit")
    try:
        git("merge-base", "--is-ancestor", commit, main, cwd=root)
    except subprocess.CalledProcessError as exc:
        raise ReleaseError(f"{tag} is not reachable from {main}") from exc
    for other in tags:
        if other != tag and parse(other.removeprefix(PREFIX)) >= parse(version):
            raise ReleaseError(f"{tag} is not newer than {other}")
    return version


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("validate", help="validate a tag, print GitHub outputs")
    check.add_argument("tag")
    check.add_argument("--main", default="origin/main")
    commands.add_parser("notes", help="print the notes of the declared version")
    args = parser.parse_args(argv)
    try:
        if args.command == "notes":
            print(notes(ROOT, declared_version(ROOT)))
        else:
            version = validate(args.tag, args.main)
            print(f"version={version}")
            print(f"preview={str(is_preview(version)).lower()}")
    except ReleaseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
