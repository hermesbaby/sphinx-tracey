"""Read-only, self-contained HTML explorer (REQ-064, REQ-065)."""

from __future__ import annotations

import html
import json
from importlib.resources import files

from docutils import nodes

from .syntax import parse_identifier
from .tif import TIFError, safe_uri
from .views import report_analysis


def inert_json(value):
    """JSON in a script data element, never interpolated into executable JS."""
    return (
        json.dumps(value, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


def native_destination(linker, text):
    node = linker.link(text)
    if isinstance(node, nodes.reference):
        if node.get("refid"):
            return "#" + node["refid"]
        uri = node.get("refuri")
        # Native relative routes are trusted builder output; external URLs
        # must independently satisfy the TIF contract.
        if uri and (node.get("internal") or safe_uri(uri)):
            return uri
    return None


def render_explorer(model, options, domain, linker):
    """Omit interactive UI completely outside native HTML."""
    if linker.builder.name not in {"html", "dirhtml", "singlehtml"}:
        return []
    try:
        snapshot = report_analysis(domain).model
    except TIFError as exc:
        return [nodes.paragraph("", f"Traceability explorer unavailable: {exc}")]
    first = not getattr(linker, "explorer_emitted", False)
    linker.explorer_emitted = True
    markup = []
    if first:
        presentation = []
        for artifact in snapshot["artifacts"]:
            item = artifact["identity"]
            identifier = parse_identifier(item["id"])
            presentation.append(
                {
                    "identity": item,
                    "family": str(identifier.family),
                    "numbered": identifier.family.numbered,
                    "href": native_destination(linker, item["id"]),
                }
            )
        resources = files("sphinx_tracey").joinpath("static")
        css = resources.joinpath("explorer.css").read_text(encoding="utf-8")
        js = resources.joinpath("explorer.js").read_text(encoding="utf-8")
        data = inert_json({"model": snapshot, "presentation": presentation})
        markup.extend(
            [
                '<script type="application/json" class="tracey-explorer-data">',
                data,
                "</script>",
                "<style>",
                css,
                "</style>",
                "<script>",
                js,
                "</script>",
            ]
        )
    markup.extend(
        [
            '<section class="tracey-explorer" data-options="',
            html.escape(inert_json(options), quote=True),
            '" aria-label="Traceability explorer">',
            "<noscript>Enable JavaScript to explore this read-only model.</noscript>",
            "</section>",
        ]
    )
    return [nodes.raw("", "".join(markup), format="html")]
