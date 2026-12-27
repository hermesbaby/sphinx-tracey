"""The command ``sphinx-tracey`` (REQ-012)."""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.errors import SphinxError
from sphinx.util.docutils import docutils_namespace, patch_docutils

from . import __version__
from .allocation import AllocationError, apply, plan
from .git import query
from .locking import LockTimeout, file_lock


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sphinx-tracey",
        description="Author engineering artifacts with sphinx-tracey.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    allocate = commands.add_parser(
        "allocate",
        help="replace pending numbers such as ^REQ-000 in the sources",
        description="Read the complete documentation with its own configuration and replace "
        "pending numbers such as ^REQ-000 by the next free ones. Nothing is written if the "
        "documentation contains invalid or contradictory definitions.",
    )
    allocate.add_argument(
        "sourcedir", type=Path, help="the source directory of the documentation"
    )
    allocate.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="show the new numbers without changing any file",
    )
    allocate.add_argument(
        "-c",
        dest="confdir",
        type=Path,
        metavar="PATH",
        help="the directory of conf.py (default: the source directory)",
    )
    allocate.add_argument(
        "-d",
        dest="doctreedir",
        type=Path,
        metavar="PATH",
        help="a cache directory that accelerates repeated calls; do not "
        "share it with sphinx-build",
    )
    allocate.add_argument(
        "-D",
        dest="define",
        action="append",
        default=[],
        metavar="NAME=VALUE",
        help="override a setting of conf.py",
    )
    return parser


def allocate(args: argparse.Namespace) -> int:
    srcdir = args.sourcedir.resolve()
    confdir = (args.confdir or args.sourcedir).resolve()
    overrides = {}
    for definition in args.define:
        name, separator, value = definition.partition("=")
        if not separator:
            print("error: -D expects NAME=VALUE", file=sys.stderr)
            return 2
        overrides[name] = value
    key = hashlib.sha256(os.fsencode(os.path.normcase(srcdir))).hexdigest()[:20]
    lock = Path(tempfile.gettempdir(), f"sphinx-tracey-{key}.lock")
    try:
        # Other allocators must not read the sources before this one is done.
        with file_lock(lock), tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            doctrees = (
                args.doctreedir.resolve() if args.doctreedir else out / "doctrees"
            )
            return _allocate(
                srcdir, confdir, out / "out", doctrees, overrides, args.dry_run
            )
    except AllocationError as exc:
        print(f"error: {exc} [tracey.{exc.code}]", file=sys.stderr)
    except LockTimeout as exc:
        print(f"error: {exc} [tracey.allocation_conflict]", file=sys.stderr)
    except SphinxError as exc:
        print(f"error: {exc.category}: {exc}", file=sys.stderr)
        return 2
    return 1


def _allocate(
    srcdir: Path,
    confdir: Path,
    out: Path,
    doctrees: Path,
    overrides: dict[str, str],
    dry_run: bool,
) -> int:
    warnings = io.StringIO()
    with patch_docutils(confdir), docutils_namespace():
        app = Sphinx(
            srcdir,
            confdir,
            out,
            doctrees,
            "tracey",
            overrides,
            status=None,
            warning=warnings,
        )
        app.build()
    domain = app.env.get_domain("tracey")
    model = domain.model
    if model.unsafe:
        for item in model.unsafe:
            print(
                f"{item.location or 'conf.py'}: {item.severity.upper()}: {item.text} "
                f"[tracey.{item.code}]",
                file=sys.stderr,
            )
        raise AllocationError(
            "allocation_conflict",
            "nothing was changed; correct these definitions first",
        )
    for item in model.diagnostics:
        if item.code.startswith("inventory_"):
            print(f"warning: {item.text} [tracey.{item.code}]", file=sys.stderr)
    worktree = query("rev-parse", "--show-toplevel", cwd=srcdir)
    root = Path(worktree) if worktree else srcdir
    assignments = plan(model, srcdir, root)
    if not assignments:
        print("No pending numbers.")
        return 0
    digests: dict[str, str] = {}
    for path, digest in domain.source_snapshots:
        if digests.setdefault(path, digest) != digest:
            raise AllocationError(
                "allocation_conflict", f"{path} changed while it was read; run it again"
            )
    apply(assignments, srcdir, digests, root, dry_run)
    for item in assignments:
        print(f"{item.definition.location}: {item.definition.id} -> {item.id}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    return allocate(args)


if __name__ == "__main__":
    raise SystemExit(main())
