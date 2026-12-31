"""Project-specific ChronVer profile (DD-15, DD-16; design section 7).

Git release tags ``vYYYY.MM.DD.i`` are the only version authority. ``i`` is a
global counter, starting at 1, that never resets. setuptools-scm derives the
package version from the tag; this tool checks the rules it does not know::

    python tools/chronver.py next                  # tag to create next
    python tools/chronver.py validate TAG --main origin/main

The VS Code extension uses the same profile with its own sequence of tags
(ADR-028). Its tags have a prefix: ``vscode-vYYYY.MM.DD.i``::

    python tools/chronver.py --prefix vscode- next
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

TAG_PATTERN = re.compile(r"v([0-9]{4})\.([0-9]{2})\.([0-9]{2})\.([1-9][0-9]*)")
ROOT = Path(__file__).resolve().parent.parent


class ChronVerError(ValueError):
    """A tag or the release sequence violates the ChronVer profile."""


class Release(NamedTuple):
    """A parsed release tag."""

    date: dt.date
    counter: int

    @classmethod
    def parse(cls, tag: str) -> Release:
        match = TAG_PATTERN.fullmatch(tag)
        if match is None:
            raise ChronVerError(f"{tag!r} does not match vYYYY.MM.DD.i")
        year, month, day, counter = map(int, match.groups())
        try:
            return cls(dt.date(year, month, day), counter)
        except ValueError as exc:
            raise ChronVerError(f"{tag!r} has no real calendar date: {exc}") from exc

    @property
    def tag(self) -> str:
        return f"v{self.date:%Y.%m.%d}.{self.counter}"

    @property
    def version(self) -> str:
        """The normalized version that the distributions must have."""
        date = self.date
        return f"{date.year}.{date.month}.{date.day}.{self.counter}"


def releases(tags: list[str]) -> list[Release]:
    """Return the releases among *tags* by counter; ignore unrelated tags."""
    return sorted(
        (Release.parse(tag) for tag in tags if TAG_PATTERN.fullmatch(tag)),
        key=lambda release: (release.counter, release.date),
    )


def check_sequence(tag: str, tags: list[str]) -> Release:
    """Validate *tag* within the global, monotonic release sequence."""
    release = Release.parse(tag)
    others = [other for other in releases(tags) if other != release]
    all_releases = sorted([release, *others], key=lambda item: item.counter)
    if [item.counter for item in all_releases] != list(
        range(1, all_releases[-1].counter + 1)
    ):
        raise ChronVerError("release counters must be contiguous and unique")
    for other in others:
        if other.counter == release.counter:
            raise ChronVerError(
                f"counter {release.counter} is already used by {other.tag}"
            )
        ordered = (other.counter < release.counter) == (other.date < release.date)
        if other.date != release.date and not ordered:
            raise ChronVerError(f"date of {tag} contradicts the order of {other.tag}")
    if release.counter > 1 and release.counter - 1 not in {o.counter for o in others}:
        raise ChronVerError(
            f"{tag} does not follow a release with counter {release.counter - 1}"
        )
    return release


def next_release(tags: list[str], today: dt.date) -> Release:
    """Return the release to tag next, using the UTC calendar date *today*."""
    previous = releases(tags)
    if not previous:
        return Release(today, 1)
    return check_sequence(Release(today, previous[-1].counter + 1).tag, tags)


def parse(tag):
    match = TAG_PATTERN.fullmatch(tag)
    if not match:
        raise ValueError(f"invalid ChronVer tag: {tag}")
    y, m, d, n = map(int, match.groups())
    return dt.date(y, m, d), n


def validate(tags, candidate, today):
    releases = sorted((parse(tag), tag) for tag in tags)
    if candidate not in tags:
        raise ValueError("candidate must be an existing tag")
    if len(releases) != len(set(tags)):
        raise ValueError("duplicate tags")
    for expected, ((day, number), tag) in enumerate(releases, 1):
        if number != expected or day > today:
            raise ValueError(f"invalid release sequence/date: {tag}")
    if releases[-1][1] != candidate:
        raise ValueError("candidate is not latest release")


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout.strip()


def without_prefix(tags: list[str], prefix: str) -> list[str]:
    """Return the tags of one product without their *prefix*."""
    return [tag.removeprefix(prefix) for tag in tags if tag.startswith(prefix)]


def validate_release(
    tag: str, main: str, cwd: Path = ROOT, prefix: str = ""
) -> Release:
    """Fail closed unless *tag* is a valid release tag on *main* (DD-16)."""
    if not tag.startswith(prefix):
        raise ChronVerError(f"{tag!r} does not begin with {prefix!r}")
    try:
        if git("rev-parse", "--is-shallow-repository", cwd=cwd) != "false":
            raise ChronVerError("history is incomplete (shallow clone)")
        tags = without_prefix(git("tag", "--list", cwd=cwd).splitlines(), prefix)
        release = check_sequence(tag.removeprefix(prefix), tags)
        if release.date > dt.datetime.now(dt.UTC).date():
            raise ChronVerError("release date is in the future")
        commit = git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}", cwd=cwd)
        head = git("rev-parse", "--verify", "HEAD", cwd=cwd)
        git("rev-parse", "--verify", f"{main}^{{commit}}", cwd=cwd)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ChronVerError(f"cannot verify {tag}: {exc}") from exc
    if commit != head:
        raise ChronVerError(f"{tag} is not the checked-out commit")
    try:
        git("merge-base", "--is-ancestor", commit, main, cwd=cwd)
    except subprocess.CalledProcessError as exc:
        raise ChronVerError(f"{tag} is not reachable from {main}") from exc
    return release


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    parser.add_argument("--prefix", default="", help="prefix of the product's tags")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("next", help="print the next release tag")
    validate = commands.add_parser("validate", help="validate a release tag")
    validate.add_argument("tag")
    validate.add_argument("--main", default="origin/main")
    args = parser.parse_args(argv)
    try:
        if args.command == "next":
            today = dt.datetime.now(dt.UTC).date()
            tags = without_prefix(git("tag", "--list").splitlines(), args.prefix)
            print(args.prefix + next_release(tags, today).tag)
        else:
            print(validate_release(args.tag, args.main, prefix=args.prefix).version)
    except ChronVerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
