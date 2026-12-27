"""Build-local artwork and provenance for this repository's Sphinx PDF."""

import os
import subprocess
from datetime import UTC, datetime
from math import ceil, isqrt
from pathlib import Path

from docutils import nodes
from sphinx.errors import ExtensionError

UNAVAILABLE = "Unavailable"
REPOSITORY = "https://github.com/hermesbaby/sphinx-tracey"
ORGANIZATION = "https://github.com/hermesbaby"


def git(root, *args):
    """Read Git without recording remote credentials or working-tree filenames."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def collect_metadata(root, build_time=None):
    """Return real checkout provenance; never infer a clean or released state."""
    root = Path(root).resolve()
    if build_time is None:
        epoch = os.environ.get("SOURCE_DATE_EPOCH")
        build_time = (
            datetime.fromtimestamp(int(epoch), UTC) if epoch else datetime.now(UTC)
        )
    metadata = {
        "Version": "Unreleased",
        "Describe": UNAVAILABLE,
        "Commit": UNAVAILABLE,
        "Branch": UNAVAILABLE,
        "Tag": UNAVAILABLE,
        "Distance": UNAVAILABLE,
        "WorkingTree": UNAVAILABLE,
        "CommitDate": UNAVAILABLE,
        "BuildDate": build_time.astimezone(UTC).strftime("%Y-%m-%d %H:%M:%S"),
    }
    top = git(root, "rev-parse", "--show-toplevel")
    if top is None or Path(top).resolve() != root:
        return metadata
    commit = git(root, "rev-parse", "HEAD")
    if commit is None:
        return metadata
    metadata["Commit"] = commit
    metadata["Branch"] = (
        git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or "Detached HEAD"
    )
    metadata["Describe"] = (
        git(
            root,
            "describe",
            "--tags",
            "--long",
            "--always",
            "--dirty",
            "--match",
            "v[0-9]*",
        )
        or UNAVAILABLE
    )
    status = git(root, "status", "--porcelain", "--untracked-files=normal")
    if status is not None:
        metadata["WorkingTree"] = "Dirty" if status else "Clean"
    timestamp = git(root, "show", "-s", "--format=%ct", "HEAD")
    if timestamp is not None:
        metadata["CommitDate"] = datetime.fromtimestamp(int(timestamp), UTC).strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    shallow = git(root, "rev-parse", "--is-shallow-repository")
    if shallow != "false":
        metadata["Version"] = "Unknown (shallow history)"
        return metadata
    tag = git(root, "describe", "--tags", "--abbrev=0", "--match", "v[0-9]*")
    if tag is None:
        metadata["Tag"] = "None"
        return metadata
    metadata["Tag"] = tag
    distance = git(root, "rev-list", "--count", f"{tag}..HEAD")
    if distance is not None:
        metadata["Distance"] = distance
        metadata["Version"] = (
            tag
            if distance == "0" and metadata["WorkingTree"] == "Clean"
            else f"{tag} (development)"
        )
    return metadata


def latex_value(value):
    """Escape dynamic values, including Git ref characters, for pdfLaTeX."""
    characters = {
        "\\": r"\textbackslash{}",
        "{": r"\{",
        "}": r"\}",
        "$": r"\$",
        "&": r"\&",
        "#": r"\#",
        "_": r"\_",
        "%": r"\%",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    # Keep arbitrary non-ASCII ref names printable on the pinned pdfLaTeX engine.
    printable = str(value).encode("ascii", "backslashreplace").decode("ascii")
    return "".join(characters.get(char, char) for char in printable)


def prepare_pdf(app):
    """Generate only build-directory files, and only for the LaTeX builder."""
    if app.builder.name != "latex":
        return
    source = Path(app.confdir)
    output = Path(app.outdir)
    output.mkdir(parents=True, exist_ok=True)
    metadata = collect_metadata(source.parent)
    metadata["Author"] = app.config.author
    metadata["Repository"] = REPOSITORY
    metadata["OrganizationUrl"] = ORGANIZATION
    commands = [
        r"\newcommand{\Tracey" + key + "}{" + latex_value(value) + "}"
        for key, value in metadata.items()
    ]
    (output / "tracey-metadata.sty").write_text(
        "\n".join(commands) + "\n", encoding="utf-8"
    )
    for asset, name in (
        (source / "_static/branding/sphinx-tracey-logo.svg", "tracey-cover-logo.pdf"),
        (source / "_pdf/hermesbaby-logo.svg", "tracey-hermesbaby-logo.pdf"),
    ):
        try:
            subprocess.run(
                [
                    "inkscape",
                    str(asset),
                    "--export-type=pdf",
                    f"--export-filename={output / name}",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ExtensionError(
                f"PDF artwork conversion failed: {asset.name}"
            ) from exc


def _automatic_column_weights(group, columns):
    """Estimate readable proportions from native cell text, not Markdown padding."""
    lengths = [1] * len(columns)
    words = [1] * len(columns)
    for section in group.children:
        if not isinstance(section, (nodes.thead, nodes.tbody)):
            continue
        for row in section.children:
            entries = [
                child for child in row.children if isinstance(child, nodes.entry)
            ]
            # Keep native widths for tables with merged cells: a simple column
            # estimate cannot reliably associate their text with individual columns.
            if len(entries) != len(columns) or any(
                entry.get("morecols") or entry.get("morerows") for entry in entries
            ):
                return [column["colwidth"] for column in columns]
            for index, entry in enumerate(entries):
                text = entry.astext()
                length = max(map(len, text.splitlines()), default=0)
                lengths[index] = max(lengths[index], length)
                words[index] = max(words[index], max(map(len, text.split()), default=0))
    # Reserve room for short identifiers and unbreakable literal words first.
    # These are heuristics in points for our 10pt, 170mm-wide design, not fixed
    # LaTeX widths: Sphinx normalizes their proportions to the actual linewidth.
    minimums = [min(200, max(36, 12 + 5 * word)) for word in words]
    spare = max(0, 480 - sum(minimums))
    weights = [max(1, isqrt(length)) for length in lengths]
    total = sum(weights)
    return [
        minimum + spare * weight // total
        for minimum, weight in zip(minimums, weights, strict=True)
    ]


def _estimated_table_lines(group, columns):
    """Estimate height sufficiently conservatively to page tall prose tables."""
    weights = [column["colwidth"] for column in columns]
    total = sum(weights)
    capacities = [max(1, int((480 * weight / total - 12) / 5)) for weight in weights]
    lines = 0
    for section in group.children:
        if not isinstance(section, (nodes.thead, nodes.tbody)):
            continue
        for row in section.children:
            entries = [
                child for child in row.children if isinstance(child, nodes.entry)
            ]
            lines += 1 + max(
                (
                    sum(
                        max(1, ceil(len(line) / capacity))
                        for line in entry.astext().splitlines()
                    )
                    for entry, capacity in zip(entries, capacities, strict=False)
                ),
                default=1,
            )
    return lines


def paginate_pdf_tables(app, doctree, docname):
    """Fill the local line width and paginate substantial native PDF tables."""
    if app.builder.name != "latex":
        return
    for table in doctree.findall(nodes.table):
        classes = table["classes"]
        tall = False
        for group in table.children:
            if not isinstance(group, nodes.tgroup):
                continue
            columns = [
                child for child in group.children if isinstance(child, nodes.colspec)
            ]
            if not columns:
                continue
            if "colwidths-given" not in classes:
                weights = _automatic_column_weights(group, columns)
                for column, weight in zip(columns, weights, strict=True):
                    column["colwidth"] = weight
            if "colwidths-auto" in classes:
                classes.remove("colwidths-auto")
            if "colwidths-given" not in classes:
                classes.append("colwidths-given")
            # Sphinx normalizes the column weights against the local line width.
            table["width"] = "100%"
            tall |= _estimated_table_lines(group, columns) >= 40
        if tall or len(list(table.findall(nodes.row))) >= 18:
            if "longtable" not in classes:
                classes.append("longtable")
