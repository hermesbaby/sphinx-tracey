"""Read-only local graphical label observation (EXP-10 and EXP-11)."""

from __future__ import annotations

import base64
import hashlib
import re
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from dataclasses import replace
from html.parser import HTMLParser
from pathlib import Path

from docutils import nodes

from .diagnostics import Diagnostic, Location
from .model import Block, Placement, Resource
from .syntax import scan_references

MAX_XML = 16 * 1024 * 1024
_FORMATS = {".svg", ".drawio"}


def xml(raw):
    if len(raw) > MAX_XML:
        raise ValueError("graphical XML exceeds size limit")
    text = raw.decode("utf-8-sig")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)", text, re.I):
        raise ValueError("DTD and entities are not permitted")
    return ET.fromstring(text)


def tag(element):
    return element.tag.rsplit("}", 1)[-1]


class LabelHTML(HTMLParser):
    """Read label text without interpreting scripts, styles or attributes."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, name, attrs):
        if name in {"script", "style"}:
            self.hidden += 1
        elif name in {"br", "p", "div"}:
            self.parts.append(" ")

    def handle_endtag(self, name):
        if name in {"script", "style"} and self.hidden:
            self.hidden -= 1
        elif name in {"p", "div"}:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def html_text(value):
    parser = LabelHTML()
    parser.feed(value)
    parser.close()
    return "".join(parser.parts)


def model_labels(root):
    pages = [root] if tag(root) == "mxGraphModel" else root.findall("diagram")
    if not pages:
        raise ValueError("missing Draw.io model")
    for number, page in enumerate(pages):
        model = page if tag(page) == "mxGraphModel" else page.find("mxGraphModel")
        if model is None:
            packed = base64.b64decode((page.text or "").strip(), validate=True)
            inflater = zlib.decompressobj(-15)
            raw = inflater.decompress(packed, MAX_XML + 1)
            if (
                len(raw) > MAX_XML
                or inflater.unconsumed_tail
                or not inflater.eof
                or inflater.unused_data
            ):
                raise ValueError("invalid or oversized compressed Draw.io page")
            model = xml(urllib.parse.unquote_to_bytes(raw))
        if tag(model) != "mxGraphModel":
            raise ValueError("invalid Draw.io model")
        for index, cell in enumerate(model.iter()):
            key = (
                "value"
                if tag(cell) == "mxCell"
                else "label"
                if tag(cell) in {"object", "UserObject"}
                else None
            )
            if key and cell.get(key):
                yield (
                    f"drawio/{page.get('id', number)}/{cell.get('id', index)}",
                    html_text(cell.get(key)),
                )


def svg_labels(root):
    if root.get("content") is not None:
        yield from model_labels(xml(root.get("content").encode()))
        return

    excluded = {"script", "style", "metadata", "defs", "title", "desc", "path"}

    def hidden(element):
        return (
            tag(element) in excluded
            or element.get("display") == "none"
            or element.get("visibility") == "hidden"
        )

    def parts(element):
        if hidden(element):
            return ""
        return (element.text or "") + "".join(
            parts(child) + (child.tail or "") for child in element
        )

    def visit(element, path):
        if hidden(element):
            return
        kind = tag(element)
        if kind in {"text", "foreignObject"}:
            yield f"svg/{element.get('id', path)}", parts(element)
        elif kind == "switch":
            children = list(element)
            preferred = next(
                (child for child in children if tag(child) == "foreignObject"), None
            )
            if preferred is not None:
                yield from visit(preferred, path + "/foreignObject")
            elif len(children) == 1:
                yield from visit(children[0], path + "/0")
            else:
                raise ValueError("unsupported SVG switch alternatives")
        else:
            for index, child in enumerate(element):
                yield from visit(child, f"{path}/{index}")

    yield from visit(root, "0")


DIAGRAM = "tracey_diagram_input"


def diagram_format(name):
    if name in {"uml", "plantuml", "puml"}:
        return "plantuml"
    if name in {"mermaid", "mmd"}:
        return "mermaid"
    return None


def annotate_diagram(
    renderer,
    result,
    name,
    first_line,
    content,
    position,
    additional_options,
    block_text,
):
    from myst_parser.mdit_to_docutils.base import parse_directive_text

    kind = diagram_format(name)
    for root in result:
        for node in root.findall(nodes.Element):
            if node.tagname != kind:
                continue
            if kind == "plantuml":
                from sphinxcontrib.plantuml import UmlDirective as Directive
            else:
                from sphinxcontrib.mermaid import Mermaid as Directive
            parsed = parse_directive_text(
                Directive,
                first_line,
                content,
                line=position if block_text is not None else None,
                additional_options=additional_options,
            )
            path = parsed.arguments[0] if parsed.arguments else None
            node[DIAGRAM] = (
                kind,
                path,
                None if path else "\n".join(parsed.body),
                position + parsed.body_offset + 1,
                str(renderer.document["source"]),
                position,
            )


def collect_placements(collector):
    """Record only effective native image or diagram nodes."""
    root = Path(collector.env.srcdir).resolve()
    for ordinal, image in enumerate(collector.document.findall(nodes.Element)):
        if collector.condition(image):
            continue
        if DIAGRAM in image:
            kind, uri, content, first_line, source, line = image[DIAGRAM]
        elif isinstance(image, nodes.image):
            uri = image.get("uri", "")
            if Path(uri).suffix.lower() not in _FORMATS:
                continue
            kind, content, first_line = None, None, 1
            source, line = (
                image.source or collector.env.doc2path(collector.docname),
                image.line or 1,
            )
        else:
            continue
        location = Location(collector.display(source), line)
        if uri is None:
            relative, filename = location.path, source
        else:
            if urllib.parse.urlsplit(uri).scheme or uri.startswith("//"):
                continue
            relative, filename = collector.env.relfn2path(uri, collector.docname)
        path = Path(filename)
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            collector.report(
                "unsupported_context",
                "graphical resource escapes source tree",
                location,
            )
            continue
        if uri is not None:
            collector.env.note_dependency(relative)
        collector.data.placements.append(
            Placement(
                Path(relative).as_posix(),
                location,
                ordinal,
                collector.owner(image),
                kind,
                content,
                first_line,
            )
        )


def textual_labels(content, kind, first_line):
    """Conservative visible label grammar; never scan aliases or directives."""
    for line, text in enumerate(content.splitlines(), first_line):
        if kind == "plantuml":
            if text.lstrip().startswith(("'", "@", "!")):
                continue
            patterns = [
                r'^\s*(?:component|class|actor|participant|rectangle|state|database|usecase|node|queue|interface|package)\s+"([^"]+)"',
                r"^\s*\w+\s+[-.]+>+\s+\w+\s*:\s*(.+)",
                r"^\s*note\s+(?:left|right|top|bottom)(?:\s+of\s+\w+)?\s*:\s*(.+)",
            ]
        else:
            if text.lstrip().startswith(("%%", "click ", "---")):
                continue
            patterns = [
                r'\w+\[\s*"([^"]+)"\s*\]',
                r"--[>-]+\|([^|]+)\|",
                r'\w+\[([^"\]]+)\]',
            ]
        for pattern in patterns:
            for match in re.finditer(pattern, text):
                yield f"{kind}/line-{line}:{match.start(1) + 1}", match[1]


def incorporate(documents, root):
    """Parse each asset once in the master; never persist derived occurrences."""
    cache = {}
    derived = {}
    for name, original in documents.items():
        if not original.placements:
            derived[name] = original
            continue
        document = replace(
            original,
            words=original.words.copy(),
            blocks=original.blocks.copy(),
            diagnostics=original.diagnostics.copy(),
        )
        derived[name] = document
        for placement in document.placements:
            key = (
                placement.path,
                placement.format,
                placement.content,
                placement.first_line,
            )
            if key not in cache:
                try:
                    path = root / placement.path
                    if path.is_symlink() or not path.resolve().is_relative_to(
                        root.resolve()
                    ):
                        raise ValueError("graphical resource escapes source tree")
                    with path.open("rb") as file:
                        raw = file.read(MAX_XML + 1)
                    if len(raw) > MAX_XML:
                        raise ValueError("graphical source exceeds size limit")
                    if placement.format:
                        content = (
                            placement.content
                            if placement.content is not None
                            else raw.decode("utf-8-sig")
                        )
                        labels = tuple(
                            textual_labels(
                                content,
                                placement.format,
                                placement.first_line
                                if placement.content is not None
                                else 1,
                            )
                        )
                    else:
                        tree = xml(raw)
                        if path.suffix.lower() == ".svg" and tag(tree) == "svg":
                            labels = tuple(svg_labels(tree))
                        elif path.suffix.lower() == ".drawio":
                            labels = tuple(model_labels(tree))
                        else:
                            raise ValueError("unsupported graphical XML root")
                    cache[key] = (hashlib.sha256(raw).hexdigest(), labels)
                except (
                    OSError,
                    ValueError,
                    ET.ParseError,
                    zlib.error,
                    RecursionError,
                ) as exc:
                    cache[key] = str(exc)
            resource = cache[key]
            if isinstance(resource, str):
                document.diagnostics.append(
                    Diagnostic(
                        "unsupported_context",
                        f"cannot read {placement.path}: {resource}",
                        placement.location,
                    )
                )
                continue
            digest, labels = resource
            for locator, label in labels:
                index = len(document.blocks)
                document.blocks.append(
                    Block(
                        placement.path,
                        placement.owner,
                        Resource(
                            placement.path,
                            digest,
                            locator,
                            placement.location,
                            placement.ordinal,
                            name,
                        ),
                    )
                )
                for offset, word in scan_references(label):
                    document.words[word] = document.words.get(word, ()) + (
                        index,
                        0,
                        offset + 1,
                    )
    return derived
