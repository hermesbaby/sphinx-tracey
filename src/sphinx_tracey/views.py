"""Generated views of the model (REQ-026, REQ-049, DD-10).

The directives only store their options. The content is created when a
document is written, so that it always shows the complete model. Generated
links are never authored occurrences.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from fnmatch import fnmatchcase
from typing import TYPE_CHECKING, Any, ClassVar

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.util.docutils import SphinxDirective

from .model import Edge, Item, Model
from .relationships import GENERIC, ConfigurationError, parse_family
from .syntax import MAX_DIGITS, Family, natural_key, parse_identifier

if TYPE_CHECKING:
    from .domain import TraceyDomain
    from .links import Linker

COLUMNS = {
    "id": "ID",
    "title": "Title",
    "document": "Document",
    "family": "Family",
    "scope": "Scope",
    "outgoing": "Outgoing",
    "incoming": "Incoming",
    "provenance": "Provenance",
}


class tracey_view(nodes.General, nodes.Element):
    """The placeholder of a generated view."""


def _list(argument: str) -> list[str]:
    values = [value.strip() for value in (argument or "").split(",")]
    if not all(values):
        raise ValueError("expected a comma-separated list")
    return values


def _families(argument: str) -> list[Family]:
    try:
        return [parse_family(value) for value in _list(argument)]
    except ConfigurationError as exc:
        raise ValueError(str(exc)) from exc


def _selectors(argument: str) -> list[str]:
    """Canonical selectors, which the explorer compares as text (REQ-074)."""
    return list(dict.fromkeys(family.selector for family in _families(argument)))


def _columns(argument: str) -> list[str]:
    values = _list(argument)
    unknown = [value for value in values if value not in COLUMNS]
    if unknown:
        raise ValueError(f"unknown columns {unknown}; choose from {', '.join(COLUMNS)}")
    return values


_FILTERS: dict[str, Callable[[str], Any]] = {
    "family": _families,
    "id": _list,
    "document": _list,
    "scope": _list,
    "within": directives.unchanged_required,
    "exclude-within": directives.unchanged_required,
    "sort": lambda value: directives.choice(value, ("id", "document")),
    "external": directives.flag,
}


class _View(SphinxDirective):
    """Store the validated options of a view."""

    has_content = False
    kind: ClassVar[str]
    required: ClassVar[tuple[str, ...]] = ()

    def run(self) -> list[nodes.Node]:
        for name in self.required:
            if name not in self.options:
                raise self.error(f"{self.name} needs the option :{name}:")
        node = tracey_view(kind=self.kind, options=dict(self.options))
        self.set_source_info(node)
        return [node]


class TraceNextId(_View):
    """Show the next free number of each family."""

    kind = "next-id"
    option_spec = {"family": _families}


class TraceIndex(_View):
    """Show items in a table, optionally with their relationships."""

    kind = "index"
    option_spec = {**_FILTERS, "columns": _columns, "type": _list}


class TraceList(_View):
    """Show items in a list."""

    kind = "list"
    option_spec = _FILTERS


class TraceMatrix(_View):
    """Show the direct relationships between two groups of families."""

    kind = "matrix"
    required = ("rows", "columns")
    option_spec = {
        **{k: v for k, v in _FILTERS.items() if k != "family"},
        "rows": _families,
        "columns": _families,
        "type": _list,
        "direction": lambda value: directives.choice(value, ("outgoing", "incoming")),
    }


class TraceReport(_View):
    """Show coverage and explainable direct or multi-hop paths (REQ-063)."""

    kind = "report"
    option_spec = {
        "source": _list,
        "target": _list,
        "source-id": _list,
        "target-id": _list,
        "source-project": _list,
        "target-project": _list,
        "project": _list,
        "relationship": _list,
        "direction": lambda value: directives.choice(
            value, ("forward", "backward", "both")
        ),
        "max-depth": directives.nonnegative_int,
        "min-coverage": directives.unchanged_required,
        "uncovered": directives.flag,
    }


def report_query(options):
    from .analysis import Query, Selection

    def selection(prefix):
        return Selection(
            tuple(options.get(prefix, ())),
            tuple(options.get(prefix + "-id", ())),
            tuple(options.get(prefix + "-project", ())),
        )

    return Query(
        selection("source"),
        selection("target"),
        tuple(options.get("relationship", ())),
        options.get("direction", "forward"),
        options.get("max-depth", 1),
        tuple(options.get("project", ())),
    )


def report_analysis(domain):
    from .analysis import Analysis
    from .tif_export import export_tif

    engine = getattr(domain, "_report_analysis", None)
    if engine is None:
        engine = domain._report_analysis = Analysis(
            export_tif(domain.app, domain.model)
        )
    return engine


def check_report(domain, options, location):
    from decimal import Decimal, InvalidOperation

    from .analysis import AnalysisError, assess
    from .diagnostics import Diagnostic
    from .tif import TIFError

    try:
        result = report_analysis(domain).query(report_query(options))
        outcome = assess(result, Decimal(options["min-coverage"]))
        if outcome != "pass":
            domain.log(
                Diagnostic(
                    "report_coverage",
                    f"coverage gate {outcome}: {result['numerator']}/{result['denominator']} "
                    f"against {options['min-coverage']}%",
                    location,
                )
            )
    except (AnalysisError, TIFError, InvalidOperation) as exc:
        domain.log(Diagnostic("report_coverage", str(exc), location))


def _render_report(model, options, domain, linker):
    from .analysis import AnalysisError
    from .tif import TIFError

    try:
        result = report_analysis(domain).query(report_query(options))
    except (AnalysisError, TIFError) as exc:
        return _empty(f"Analysis unavailable: {exc}")

    def linked(item):
        trace_item = model.items.get(item["id"])
        project = (
            trace_item.external.project
            if trace_item and trace_item.external
            else domain.env.config.project
        )
        if trace_item and project == item["project"]:
            return linker.link(item["id"])
        return nodes.Text(f"{item['project']}:{item['id']}")

    coverage = result["coverage"]
    summary = (
        f"Coverage: {result['numerator']}/{result['denominator']} ({coverage:.2f}%)"
        if coverage is not None
        else "Coverage: no source items"
    )
    if result["targetCount"] == 0:
        summary += "; no target items"
    if result["status"] != "complete":
        summary += "; incomplete or invalid evidence (unknown coverage)"
    body = []
    if "uncovered" not in options:
        for path in result["paths"]:
            steps = []
            for step in path["steps"]:
                if steps:
                    steps.append(nodes.Text("; "))
                steps.extend(
                    [
                        linked(step["source"]),
                        nodes.Text(f" {step['type']} "),
                        linked(step["target"]),
                        nodes.Text(f" ({step['direction']})"),
                    ]
                )
            body.append([[linked(path["source"])], [linked(path["target"])], steps])
    for item in result["uncovered"]:
        body.append([[linked(item)], [nodes.Text("Uncovered")], []])
    output = [nodes.paragraph("", summary, classes=["tracey-view"])]
    if body:
        output.append(
            _table(["Source", "Target", "Canonical path"], body, "tracey-report")
        )
    return output


class TraceExplorer(_View):
    """Mount a locally parameterized read-only HTML explorer (REQ-066)."""

    kind = "explorer"
    option_spec = {
        "view": lambda value: directives.choice(
            value,
            ("table", "cards", "tree", "relationships", "matrix", "findings", "paths"),
        ),
        "family": _selectors,
        "project": _list,
        "relationship": _list,
    }


def _render_explorer(model, options, domain, linker):
    from .explorer import render_explorer

    return render_explorer(model, options, domain, linker)


DIRECTIVES = {
    "tracey-next-id": TraceNextId,
    "tracey-index": TraceIndex,
    "tracey-list": TraceList,
    "tracey-matrix": TraceMatrix,
    "tracey-report": TraceReport,
    "tracey-explorer": TraceExplorer,
}


# Selection


def _inside(model: Model, trace_item: Item, scope: str) -> bool:
    parent = trace_item.parent
    while parent is not None:
        if parent == scope:
            return True
        parent = model.items[parent].parent
    return False


def select(model: Model, options: dict[str, Any]) -> list[Item]:
    """Filter and sort items."""
    result = []
    for trace_item in model.items.values():
        item = trace_item.definition
        if item is None and "external" not in options:
            continue
        docname = item.docname if item else ""
        checks = (
            "family" not in options
            or trace_item.identifier.family in options["family"],
            "id" not in options
            or any(fnmatchcase(trace_item.id, p) for p in options["id"]),
            "document" not in options
            or any(fnmatchcase(docname, p) for p in options["document"]),
            "scope" not in options or trace_item.kind in options["scope"],
            "within" not in options or _inside(model, trace_item, options["within"]),
            "exclude-within" not in options
            or not _inside(model, trace_item, options["exclude-within"]),
        )
        if all(checks):
            result.append(trace_item)

    def by_id(trace_item: Item) -> tuple[object, ...]:
        return natural_key(trace_item.id)

    def by_document(trace_item: Item) -> tuple[object, ...]:
        item = trace_item.definition
        return (item is None, item.location if item else (), by_id(trace_item))

    return sorted(
        result, key=by_document if options.get("sort") == "document" else by_id
    )


def _typed(edges: Iterable[Edge], options: dict[str, Any]) -> list[Edge]:
    return [e for e in edges if "type" not in options or e.type in options["type"]]


# Rendering


def _table(
    head: Sequence[str], rows: Sequence[Sequence[list[nodes.Node]]], classes: str
) -> nodes.table:
    table = nodes.table(classes=["tracey-view", classes, "colwidths-auto"])
    group = nodes.tgroup(cols=len(head))
    table += group
    for _ in head:
        group += nodes.colspec(colwidth=max(1, 100 // len(head)))

    def line(cells: Iterable[list[nodes.Node]]) -> nodes.row:
        row = nodes.row()
        for cell in cells:
            row += nodes.entry("", nodes.paragraph("", "", *cell))
        return row

    header = nodes.thead()
    header += line([nodes.Text(title)] for title in head)
    body = nodes.tbody()
    for row in rows:
        body += line(row)
    group += header
    group += body
    return table


def _join(items: Sequence[nodes.Node]) -> list[nodes.Node]:
    result: list[nodes.Node] = []
    for item in items:
        if result:
            result.append(nodes.Text(", "))
        result.append(item)
    return result


def _empty(text: str) -> list[nodes.Node]:
    return [nodes.paragraph("", "", nodes.emphasis("", text), classes=["tracey-view"])]


def _relations(
    edges: Iterable[Edge], linker: Linker, incoming: bool
) -> list[nodes.Node]:
    """Group the links by relationship type."""
    types: dict[str, list[str]] = {}
    for edge in edges:
        types.setdefault(edge.type, []).append(edge.source if incoming else edge.target)
    result: list[nodes.Node] = []
    for name in sorted(types, key=lambda t: (t == GENERIC, t)):
        if result:
            result.append(nodes.Text("; "))
        result.append(nodes.Text(f"{name}: "))
        result += _join(
            [linker.link(t) for t in sorted(set(types[name]), key=natural_key)]
        )
    return result


def _render_next_id(
    model: Model, options: dict[str, Any], domain: TraceyDomain, linker: Linker
) -> list[nodes.Node]:
    wanted = options.get("family")
    rows = []
    for family in sorted(model.widths, key=lambda f: natural_key(str(f))):
        if wanted and family not in wanted:
            continue
        members = [
            a.identifier for a in model.items.values() if a.identifier.family == family
        ]
        if not members:
            continue
        number = max(model.slots[family]) + 1
        last = max(members, key=lambda i: (i.number, i.text))
        next_id = (
            nodes.Text("Exhausted")
            if len(str(number)) > MAX_DIGITS
            else nodes.literal("", last.with_number(number, model.widths[family]))
        )
        rows.append(
            [
                [nodes.Text(str(family))],
                [next_id],
                [linker.link(last.text)],
                [nodes.Text(str(len(members)))],
            ]
        )
    if not rows:
        return _empty("No numbered items.")
    return [_table(["Family", "Next ID", "Last ID", "Items"], rows, "tracey-next-id")]


def _render_index(
    model: Model, options: dict[str, Any], domain: TraceyDomain, linker: Linker
) -> list[nodes.Node]:
    columns = options.get("columns", ["id", "title", "document"])
    outgoing: dict[str, list[Edge]] = {}
    incoming: dict[str, list[Edge]] = {}
    for edge in _typed(model.edges, options):
        outgoing.setdefault(edge.source, []).append(edge)
        incoming.setdefault(edge.target, []).append(edge)

    def document(trace_item: Item) -> list[nodes.Node]:
        item = trace_item.definition
        if item is None:
            return [nodes.Text(trace_item.external.project)]
        title = domain.env.titles.get(item.docname)
        text = title.astext() if title is not None else item.docname
        return [linker.page(item.docname, "", nodes.inline(text, text))]

    def provenance(trace_item: Item) -> list[nodes.Node]:
        """Link graphical evidence to the enclosing authored destination."""
        items = []
        for occurrence in model.occurrences:
            resource = occurrence.resource
            if resource is None or trace_item.id not in {
                occurrence.target,
                occurrence.owner,
            }:
                continue
            owner = model.items.get(occurrence.owner)
            target = owner.definition if owner else None
            text = f"{resource.path} ({resource.locator}, text {occurrence.location.column})"
            items.append(
                linker.page(
                    target.docname if target else resource.document,
                    target.anchor if target else "",
                    nodes.inline(text, text),
                )
            )
        return _join(items)

    cells: dict[str, Callable[[Item], list[nodes.Node]]] = {
        "id": lambda a: [linker.link(a.id)],
        "title": lambda a: [nodes.Text(a.title)],
        "document": document,
        "family": lambda a: [nodes.Text(a.identifier.family.selector)],
        "scope": lambda a: [nodes.Text(a.kind)],
        "outgoing": lambda a: _relations(outgoing.get(a.id, ()), linker, False),
        "incoming": lambda a: _relations(incoming.get(a.id, ()), linker, True),
        "provenance": provenance,
    }
    rows = [
        [cells[c](trace_item) for c in columns] for trace_item in select(model, options)
    ]
    if not rows:
        return _empty("No matching items.")
    return [_table([COLUMNS[c] for c in columns], rows, "tracey-index")]


def _render_list(
    model: Model, options: dict[str, Any], domain: TraceyDomain, linker: Linker
) -> list[nodes.Node]:
    result = nodes.bullet_list(classes=["tracey-view", "tracey-list"], bullet="-")
    for trace_item in select(model, options):
        text = f" {trace_item.title}" if trace_item.title else ""
        paragraph = nodes.paragraph(
            "", "", linker.link(trace_item.id), nodes.Text(text)
        )
        result += nodes.list_item("", paragraph)
    return [result] if len(result) else _empty("No matching items.")


def _render_matrix(
    model: Model, options: dict[str, Any], domain: TraceyDomain, linker: Linker
) -> list[nodes.Node]:
    rows = select(model, {**options, "family": options["rows"]})
    columns = select(
        model,
        {
            "family": options["columns"],
            **{k: options[k] for k in ("external",) if k in options},
        },
    )
    if not rows or not columns:
        return _empty("No matching items.")
    reverse = options.get("direction") == "incoming"
    related = {
        (e.target, e.source) if reverse else (e.source, e.target)
        for e in _typed(model.edges, options)
    }
    body = []
    for row in rows:
        marks = [(row.id, column.id) in related for column in columns]
        body.append(
            [
                [linker.link(row.id)],
                *(
                    [nodes.Text("\N{MULTIPLICATION SIGN}")] if mark else []
                    for mark in marks
                ),
                [nodes.Text(str(sum(marks)))],
            ]
        )
    totals = [sum((row.id, column.id) in related for row in rows) for column in columns]
    body.append(
        [
            [nodes.Text("Total")],
            *([nodes.Text(str(t))] for t in totals),
            [nodes.Text(str(sum(totals)))],
        ]
    )
    table = _table(["", *(c.id for c in columns), "Total"], body, "tracey-matrix")
    head = next(iter(table.findall(nodes.thead)))
    for entry, column in zip(head[0].children[1:-1], columns, strict=True):
        entry[0].children = []
        entry[0] += linker.link(column.id)
    return [table]


_RENDER = {
    "next-id": _render_next_id,
    "index": _render_index,
    "list": _render_list,
    "matrix": _render_matrix,
    "report": _render_report,
    "explorer": _render_explorer,
}


def render(view: tracey_view, domain: TraceyDomain, linker: Linker) -> list[nodes.Node]:
    """Return the content of a view."""
    model, options = domain.model, view["options"]
    for name in ("within", "exclude-within"):
        text = options.get(name)
        if text is not None and (
            parse_identifier(text) is None or text not in model.items
        ):
            return _empty(f"Unknown item {text}.")
    return _RENDER[view["kind"]](model, options, domain, linker)
