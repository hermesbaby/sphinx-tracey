"""Read-only local graphical label observation (EXP-10, EXP-11, REQ-046, REQ-047)."""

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
from .diagram_text import textual_labels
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


_HIDDEN_STYLE = re.compile(
    r"(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*(?:hidden|collapse))\s*(?:!important\s*)?(?:;|$)",
    re.I,
)


def hidden_attributes(attrs):
    return (
        "hidden" in attrs
        or attrs.get("display") == "none"
        or attrs.get("visibility") in {"hidden", "collapse"}
        or _HIDDEN_STYLE.search(attrs.get("style") or "") is not None
    )


class LabelHTML(HTMLParser):
    """Read label text without interpreting scripts, styles or attributes."""

    _VOID = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.stack = []

    def handle_starttag(self, name, attrs):
        hidden = (
            self.hidden or name in {"script", "style"} or hidden_attributes(dict(attrs))
        )
        if not hidden and name in {"br", "p", "div", "li"}:
            self.parts.append(" ")
        if name not in self._VOID:
            self.stack.append((name, hidden))

    def handle_startendtag(self, name, attrs):
        self.handle_starttag(name, attrs)
        if name not in self._VOID:
            self.handle_endtag(name)

    @property
    def hidden(self):
        return bool(self.stack and self.stack[-1][1])

    def handle_endtag(self, name):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == name:
                del self.stack[index:]
                break
        if not self.hidden and name in {"p", "div", "li"}:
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
    if tag(root) not in {"mxGraphModel", "mxfile"}:
        raise ValueError("invalid Draw.io root")
    pages = [root] if tag(root) == "mxGraphModel" else root.findall("diagram")
    page_ids = [page.get("id", str(number)) for number, page in enumerate(pages)]
    if len(set(page_ids)) != len(page_ids):
        raise ValueError("duplicate Draw.io page ID")
    if not pages:
        raise ValueError("missing Draw.io model")
    expanded_bytes = 0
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
            expanded_bytes += len(raw)
            if expanded_bytes > MAX_XML:
                raise ValueError("combined Draw.io page expansion exceeds size limit")
            model = xml(urllib.parse.unquote_to_bytes(raw))
        if tag(model) != "mxGraphModel":
            raise ValueError("invalid Draw.io model")
        records = []
        by_id = {}
        wrapped = set()
        for index, cell in enumerate(model.iter()):
            if id(cell) in wrapped:
                continue
            kind = tag(cell)
            if kind not in {"mxCell", "object", "UserObject"}:
                continue
            inner = cell.find("mxCell") if kind != "mxCell" else None
            if inner is not None:
                wrapped.add(id(inner))
            native = cell.get("id") or (inner.get("id") if inner is not None else None)
            geometry = inner if inner is not None else cell
            record = (cell, geometry, native or str(index))
            records.append(record)
            for identity in {native, geometry.get("id")} - {None}:
                if identity in by_id:
                    raise ValueError("duplicate Draw.io cell ID")
                by_id[identity] = record

        def visible(record, by_id=by_id):
            seen = set()
            while record is not None:
                cell, geometry, _ = record
                if id(cell) in seen:
                    raise ValueError("cyclic Draw.io parent hierarchy")
                seen.add(id(cell))
                if cell.get("visible") == "0" or geometry.get("visible") == "0":
                    return False
                record = by_id.get(geometry.get("parent") or cell.get("parent"))
            return True

        for record in records:
            cell, geometry, native = record
            value = cell.get("value") if tag(cell) == "mxCell" else cell.get("label")
            if value is None:
                value = geometry.get("value")
            if value and visible(record):
                yield f"drawio/{page.get('id', number)}/{native}", html_text(value)


def svg_labels(root):
    if root.get("content") is not None:
        yield from model_labels(xml(root.get("content").encode()))
        return

    excluded = {"script", "style", "metadata", "defs", "title", "desc", "path"}

    def hidden(element):
        return tag(element) in excluded or hidden_attributes(element.attrib)

    def parts(element):
        if hidden(element):
            return ""
        result = (element.text or "") + "".join(
            parts(child) + (child.tail or "") for child in element
        )
        return (
            " " + result + " " if tag(element) in {"div", "p", "br", "li"} else result
        )

    def visit(element, path):
        if hidden(element):
            return
        kind = tag(element)
        if kind in {"text", "foreignObject"}:
            yield f"svg/{element.get('id', path)}", parts(element)
        elif kind == "switch":
            children = [child for child in element if not hidden(child)]
            preferred = [child for child in children if tag(child) == "foreignObject"]
            if len(preferred) > 1:
                raise ValueError("unsupported SVG switch alternatives")
            if preferred:
                yield from visit(preferred[0], path + "/foreignObject")
            elif not children:
                return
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
        ancestor = image.parent
        while ancestor is not None and not isinstance(
            ancestor, (nodes.substitution_definition, nodes.comment, nodes.raw)
        ):
            ancestor = ancestor.parent
        if ancestor is not None or collector.condition(image):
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


class ResourceReader:
    """Bounded, per-build resource cache, independent of placement ownership."""

    def __init__(self, root):
        self.root = root.resolve()
        self.cache = {}
        self.dependencies = {}
        self.raw = {}

    def read(self, relative):
        if relative not in self.raw:
            path = self.root / relative
            if path.is_symlink() or not path.resolve().is_relative_to(self.root):
                raise ValueError("graphical resource escapes source tree")
            with path.open("rb") as file:
                raw = file.read(MAX_XML + 1)
            if len(raw) > MAX_XML:
                raise ValueError("graphical source exceeds size limit")
            self.raw[relative] = raw, hashlib.sha256(raw).hexdigest()
        return self.raw[relative]

    def labels(self, relative, kind=None, content=None, first_line=1, active=()):
        key = (relative, kind, content, first_line if content is not None else 1)
        if key in active:
            raise ValueError("cyclic graphical include")
        if len(active) >= 32:
            raise ValueError("graphical include depth limit")
        if key in self.cache:
            return self.cache[key], self.dependencies[key]
        raw, digest = self.read(relative)
        dependencies = {relative}
        records = []
        if kind:
            text = content if content is not None else raw.decode("utf-8-sig")
            start = first_line if content is not None else 1
            comment = False
            frontmatter = False
            visible = []
            for value in text.splitlines():
                visible.append("")
                stripped = value.strip()
                if kind == "plantuml":
                    if stripped.startswith("/'"):
                        comment = "'/" not in stripped[2:]
                        continue
                    if comment:
                        if "'/" in stripped:
                            comment = False
                        continue
                    if stripped.startswith("!include"):
                        match = re.fullmatch(
                            r"!include\s+([A-Za-z0-9_./-]+\.puml)", stripped
                        )
                        if not match or match[1].startswith("/"):
                            raise ValueError("unsupported or remote PlantUML include")
                        child = (self.root / relative).parent / match[1]
                        if child.is_symlink() or not child.resolve().is_relative_to(
                            self.root
                        ):
                            raise ValueError("PlantUML include escapes source tree")
                        path = child.resolve().relative_to(self.root).as_posix()
                        found, transitive = self.labels(
                            path, kind, active=(*active, key)
                        )
                        records.extend(found)
                        dependencies.update(transitive)
                        continue
                else:
                    if stripped == "---":
                        frontmatter = not frontmatter
                        continue
                    if frontmatter:
                        continue
                visible[-1] = value
            records.extend(
                (
                    relative,
                    digest,
                    locator,
                    html_text(label) if re.search(r"<[A-Za-z/]", label) else label,
                )
                for locator, label in textual_labels("\n".join(visible), kind, start)
            )
        else:
            tree = xml(raw)
            suffix = Path(relative).suffix.lower()
            if suffix == ".svg" and tag(tree) == "svg":
                labels = svg_labels(tree)
            elif suffix == ".drawio":
                labels = model_labels(tree)
            else:
                raise ValueError("unsupported graphical XML root")
            records.extend(
                (relative, digest, locator, label) for locator, label in labels
            )
        self.cache[key] = tuple(dict.fromkeys(records))
        self.dependencies[key] = dependencies
        return self.cache[key], dependencies


def incorporate(documents, root, env):
    """Parse each asset once in the master; never persist derived occurrences."""
    reader = ResourceReader(root)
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
            sources=original.sources.copy(),
        )
        derived[name] = document
        for placement in document.placements:
            try:
                labels, dependencies = reader.labels(
                    placement.path,
                    placement.format,
                    placement.content,
                    placement.first_line,
                )
            except (
                OSError,
                ValueError,
                ET.ParseError,
                zlib.error,
                RecursionError,
            ) as exc:
                document.diagnostics.append(
                    Diagnostic(
                        "unsupported_context",
                        f"cannot read {placement.path}: {exc}",
                        placement.location,
                    )
                )
                continue
            for dependency in dependencies:
                document.sources.setdefault(dependency, reader.raw[dependency][1])
            for dependency in dependencies - {placement.location.path}:
                env.note_dependency(dependency, docname=name)
            for path, digest, locator, label in labels:
                index = len(document.blocks)
                document.blocks.append(
                    Block(
                        path,
                        placement.owner,
                        Resource(
                            path,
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
