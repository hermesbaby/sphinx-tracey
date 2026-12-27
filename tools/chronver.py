"""Validate release tags before building (never publishes)."""

import argparse
import re
import subprocess
from datetime import UTC, date, datetime

PATTERN = re.compile(r"v([0-9]{4})\.([0-9]{2})\.([0-9]{2})\.([1-9][0-9]*)")


def parse(tag):
    match = PATTERN.fullmatch(tag)
    if not match:
        raise ValueError(f"invalid ChronVer tag: {tag}")
    y, m, d, n = map(int, match.groups())
    return date(y, m, d), n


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


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tag")
    args = parser.parse_args()
    validate(
        git("tag", "--list", "v*").splitlines(), args.tag, datetime.now(UTC).date()
    )
    target = git("rev-parse", f"{args.tag}^{{commit}}")
    if target != git("rev-parse", "HEAD"):
        raise ValueError("checked out commit does not match tag")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", target, "origin/main"], check=True
    )


if __name__ == "__main__":
    main()
