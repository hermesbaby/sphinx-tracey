"""The command ``sphinx-tracey`` (REQ-012, REQ-061)."""

from __future__ import annotations

import hashlib
import io
import os
import sys
import tempfile
from collections.abc import Sequence
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Annotated

import click
import typer

from . import __version__
from .analysis import Analysis, AnalysisError, Query, Selection, assess
from .git import query as git_query
from .locking import LockTimeout, file_lock
from .tif import TIFError, dumps, load, verify_source_bytes

app = typer.Typer(
    add_completion=False,
    invoke_without_command=True,
    no_args_is_help=True,
    pretty_exceptions_enable=False,
    help="Author and analyze engineering traceability.",
)


@app.callback()
def root(version: Annotated[bool, typer.Option("--version", is_eager=True)] = False):
    """Tracey's command-line interface."""
    if version:
        typer.echo(__version__)
        raise typer.Exit(0)


def allocate(
    sourcedir: Path,
    dry_run: bool = False,
    confdir: Path | None = None,
    doctreedir: Path | None = None,
    define: list[str] | None = None,
) -> int:
    from sphinx.errors import SphinxError

    from .allocation import AllocationError

    srcdir = sourcedir.resolve()
    confdir = (confdir or sourcedir).resolve()
    overrides = {}
    for definition in define or []:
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
            doctrees = doctreedir.resolve() if doctreedir else out / "doctrees"
            return _allocate(srcdir, confdir, out / "out", doctrees, overrides, dry_run)
    except AllocationError as exc:
        print(f"error: {exc} [tracey.{exc.code}]", file=sys.stderr)
    except LockTimeout as exc:
        print(f"error: {exc} [tracey.allocation_conflict]", file=sys.stderr)
    except SphinxError as exc:
        print(f"error: {exc.category}: {exc}", file=sys.stderr)
        return 2
    return 1


def plan(*args, **kwargs):
    from .allocation import plan as make_plan

    return make_plan(*args, **kwargs)


def apply(*args, **kwargs):
    from .allocation import apply as apply_plan

    return apply_plan(*args, **kwargs)


def _allocate(
    srcdir: Path,
    confdir: Path,
    out: Path,
    doctrees: Path,
    overrides: dict[str, str],
    dry_run: bool,
) -> int:
    from sphinx.application import Sphinx
    from sphinx.util.docutils import docutils_namespace, patch_docutils

    from .allocation import AllocationError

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
    if getattr(app._tracey_inventory, "federated", False):
        from .tif_export import export_tif

        if not export_tif(app, model)["selection"]["complete"]:
            raise AllocationError(
                "allocation_conflict",
                "federated inventory evidence is incomplete; nothing was changed",
            )
    for item in model.diagnostics:
        if item.code.startswith("inventory_"):
            print(f"warning: {item.text} [tracey.{item.code}]", file=sys.stderr)
    worktree = git_query("rev-parse", "--show-toplevel", cwd=srcdir)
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


@app.command("allocate")
def allocate_command(
    sourcedir: Annotated[Path, typer.Argument(help="Documentation source directory")],
    dry_run: Annotated[
        bool, typer.Option("--dry-run", "-n", help="Show assignments without writing")
    ] = False,
    confdir: Annotated[
        Path | None, typer.Option("-c", help="Directory of conf.py")
    ] = None,
    doctreedir: Annotated[
        Path | None, typer.Option("-d", help="Separate Sphinx cache directory")
    ] = None,
    define: Annotated[
        list[str] | None, typer.Option("-D", help="Override NAME=VALUE")
    ] = None,
):
    """Replace pending zero-suffix identifiers with the next free ones."""
    raise typer.Exit(allocate(sourcedir, dry_run, confdir, doctreedir, define))


def _emit(data, format_):
    if format_ == "json":
        typer.echo(dumps(data), nl=False)
    elif format_ == "text":
        if "numerator" in data:
            typer.echo(
                f"Coverage: {data['numerator']}/{data['denominator']} ("
                f"{data['coverage']:.2f}%)"
                if data["coverage"] is not None
                else "Coverage: no source items"
            )
            typer.echo(f"Evidence: {data['status']}")
            for item in data["uncovered"]:
                typer.echo(f"Uncovered: {item['project']}:{item['id']}")
            for item in data["orphans"]:
                typer.echo(f"Orphan: {item['project']}:{item['id']}")
            for path in data["paths"]:
                typer.echo(
                    f"Path: {path['source']['project']}:{path['source']['id']} -> "
                    f"{path['target']['project']}:{path['target']['id']} "
                    f"({len(path['steps'])} hop(s))"
                )
                for step in path["steps"]:
                    typer.echo(
                        f"  {step['source']['project']}:{step['source']['id']} "
                        f"--{step['type']}--> {step['target']['project']}:{step['target']['id']} "
                        f"[{step['direction']}]"
                    )
            if "assessment" in data:
                typer.echo(data["assessment"].upper())
        else:
            typer.echo(f"Validity: {data['validity']}; selection: {data['selection']}")
            for source, status in data.get("sourceBytes", {}).items():
                typer.echo(f"{source}: {status}")
    else:
        raise AnalysisError("format must be text or json")


def _bad(exc):
    typer.echo(f"error: {exc}", err=True)
    raise typer.Exit(2)


@app.command()
def validate(
    model: Path,
    source_root: Annotated[Path | None, typer.Option("--source-root")] = None,
    format_: Annotated[str, typer.Option("--format")] = "text",
):
    """Validate a local TIF document and optionally verify source bytes."""
    try:
        data = load(model)
        output = {
            "schemaVersion": "1.0",
            "validity": data["validity"],
            "selection": data["selection"],
        }
        if source_root is not None:
            output["sourceBytes"] = verify_source_bytes(data, source_root)
        _emit(output, format_)
    except (TIFError, AnalysisError) as exc:
        _bad(exc)
    if (
        data["validity"] != "valid"
        or "unavailable" in output.get("sourceBytes", {}).values()
    ):
        raise typer.Exit(2)


def _query(
    model,
    source,
    target,
    source_id,
    target_id,
    source_project,
    target_project,
    project,
    relationship,
    direction,
    max_depth,
    format_,
    minimum=None,
):
    try:
        data = load(model)
        if data["validity"] == "invalid":
            raise AnalysisError("the supplied model is invalid")
        query = Query(
            Selection(
                tuple(source or ()), tuple(source_id or ()), tuple(source_project or ())
            ),
            Selection(
                tuple(target or ()), tuple(target_id or ()), tuple(target_project or ())
            ),
            tuple(relationship or ()),
            direction,
            max_depth,
            tuple(project or ()),
        )
        output = Analysis(data).query(query)
        if minimum is not None:
            threshold = Decimal(minimum)
            output["minimumCoverage"] = str(threshold)
            output["assessment"] = assess(output, threshold)
        _emit(output, format_)
    except (TIFError, AnalysisError, InvalidOperation) as exc:
        _bad(exc)
    if minimum is not None:
        raise typer.Exit({"pass": 0, "fail": 1, "unknown": 2}[output["assessment"]])


# Common argument vocabulary for both CLI commands.
Source = Annotated[
    list[str] | None,
    typer.Option("--source", help="Source family, such as REQ or 'STK:*' (repeatable)"),
]
Target = Annotated[
    list[str] | None,
    typer.Option("--target", help="Target family, such as REQ or 'STK:*' (repeatable)"),
]
SourceId = Annotated[
    list[str] | None, typer.Option("--source-id", help="Exact source ID")
]
TargetId = Annotated[
    list[str] | None, typer.Option("--target-id", help="Exact target ID")
]
SourceProject = Annotated[list[str] | None, typer.Option("--source-project")]
TargetProject = Annotated[list[str] | None, typer.Option("--target-project")]
Project = Annotated[
    list[str] | None, typer.Option("--project", help="Limit all path vertices")
]
Relationship = Annotated[
    list[str] | None, typer.Option("--relationship", help="Canonical type key")
]
Direction = Annotated[
    str, typer.Option("--direction", help="forward, backward or both")
]
Depth = Annotated[
    int, typer.Option("--max-depth", min=0, help="Hop limit; zero means unbounded")
]
Format = Annotated[str, typer.Option("--format", help="text or json")]


@app.command()
def query(
    model: Path,
    source: Source = None,
    target: Target = None,
    source_id: SourceId = None,
    target_id: TargetId = None,
    source_project: SourceProject = None,
    target_project: TargetProject = None,
    project: Project = None,
    relationship: Relationship = None,
    direction: Direction = "forward",
    max_depth: Depth = 1,
    format_: Format = "text",
):
    """Inspect direct or indirect traceability without rebuilding."""
    _query(
        model,
        source,
        target,
        source_id,
        target_id,
        source_project,
        target_project,
        project,
        relationship,
        direction,
        max_depth,
        format_,
    )


@app.command()
def check(
    model: Path,
    min_coverage: Annotated[str, typer.Option("--min-coverage")],
    source: Source = None,
    target: Target = None,
    source_id: SourceId = None,
    target_id: TargetId = None,
    source_project: SourceProject = None,
    target_project: TargetProject = None,
    project: Project = None,
    relationship: Relationship = None,
    direction: Direction = "forward",
    max_depth: Depth = 1,
    format_: Format = "text",
):
    """Evaluate an exact minimum-coverage criterion for CI."""
    _query(
        model,
        source,
        target,
        source_id,
        target_id,
        source_project,
        target_project,
        project,
        relationship,
        direction,
        max_depth,
        format_,
        min_coverage,
    )


def main(argv: Sequence[str] | None = None) -> int:
    try:
        result = app(
            args=list(argv) if argv is not None else None,
            prog_name="sphinx-tracey",
            standalone_mode=False,
        )
        return int(result or 0)
    except click.ClickException as exc:
        exc.show()
        return exc.exit_code
    except click.Abort:
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
