"""Derive definitions, scopes, mentions and declarations from a document tree.

The transform runs after parsing and before translation, so that the
semantics belong to the authored text in every output language (REQ-019).
See ADR-001 and the structural scope table of the requirements (REQ-003, REQ-044).
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import re
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import NamedTuple

from docutils import nodes
from sphinx import addnodes
from sphinx.transforms import SphinxTransform

from .diagnostics import Diagnostic, Location
from .model import (
    NO_OWNER,
    Block,
    Definition,
    DocumentData,
    Generated,
    Mention,
    RowSubject,
    Span,
    Statement,
)
from .parser import (
    AFTER_FOOTNOTE,
    ANCHOR,
    CONTENT,
    GENERATED,
    INCLUDES,
    MARKUP,
    SOURCE_CONTEXT,
    SOURCE_LINES,
    marker,
)
from .relationships import EMPTY_CELLS, Predicate, Vocabulary
from .sources import LineFinder, SourceFile, exact_inline_base, exact_word_offsets
from .syntax import explain_malformed, parse_identifier, scan_references

#: Attribute of blocks whose text can contain references.
ELIGIBLE = "tracey_eligible"
#: Attribute of scope elements with the anchors that they shall receive.
DESTINATIONS = "tracey_destinations"

OPAQUE = "\N{OBJECT REPLACEMENT CHARACTER}"
_TITLE_LENGTH = 80
_INVISIBLE = (
    nodes.comment,
    nodes.system_message,
    nodes.substitution_definition,
    addnodes.index,
)
_RAW_PROTECT = re.compile(
    r"\s*<(/?)(a|code|del|kbd|pre|s|samp|script|style)\b", re.IGNORECASE
)
_RAW_BREAK = re.compile(r"\s*<br\b", re.IGNORECASE)

#: Elements that a separate trailing anchor can identify (REQ-003).
_STRUCTURED: tuple[tuple[type[nodes.Node], str], ...] = (
    (nodes.bullet_list, "list"),
    (nodes.enumerated_list, "list"),
    (nodes.definition_list, "list"),
    (nodes.field_list, "list"),
    (nodes.table, "table"),
    (nodes.figure, "figure"),
    (nodes.image, "figure"),
    (nodes.literal_block, "listing"),
    (nodes.doctest_block, "listing"),
    (nodes.block_quote, "blockquote"),
    (nodes.Admonition, "admonition"),
    (nodes.topic, "admonition"),
    (nodes.sidebar, "admonition"),
    (nodes.math_block, "equation"),
    (nodes.container, "container"),
    (nodes.compound, "container"),
)


class Atom(NamedTuple):
    """A piece of inline content."""

    #: ``text``, ``anchor``, ``break`` or ``object``.
    kind: str
    node: nodes.Node
    text: str = ""


def atoms(block: nodes.Element) -> Iterator[Atom]:
    """Yield the inline content of a block, separating eligible text (REQ-002)."""
    protected = 0
    for child in block.children:
        if isinstance(child, nodes.Text):
            if protected:
                yield Atom("object", child, str(child))
                continue
            for index, line in enumerate(str(child).split("\n")):
                if index:
                    yield Atom("break", child)
                if line:
                    yield Atom("text", child, line)
        elif isinstance(child, nodes.raw):
            if child.get("format") == "html":
                match = _RAW_PROTECT.match(child.astext())
                if match:
                    protected = max(0, protected + (-1 if match[1] else 1))
                elif _RAW_BREAK.match(child.astext()):
                    yield Atom("break", child)
        elif isinstance(child, nodes.Element) and child.get(ANCHOR):
            yield Atom("object" if protected else "anchor", child, child.astext())
        elif not protected and child.get(MARKUP):
            yield from atoms(child)
        elif not isinstance(child, _INVISIBLE):
            yield Atom("object", child, child.astext())


class _Source(NamedTuple):
    """Where the inline content of a block was written."""

    path: str
    line: int
    content: str
    cell: int | None
    coordinates: tuple[tuple[int, int] | None, ...] | None = None
    generated: Generated | None = None
    protected: tuple[tuple[int, int], ...] = ()


class _Anchor(NamedTuple):
    node: nodes.Element
    block: nodes.Element
    source: _Source
    text: str


class _Scope(NamedTuple):
    node: nodes.Element
    kind: str
    placement: str


class _Rejected(Exception):
    """An anchor has no valid scope."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class Collector(SphinxTransform):
    """Collect the facts of one document (TST-01 to TST-07, TST-14 to TST-17)."""

    # After PreserveTranslatableMessages (10) and before Locale (20).
    default_priority = 15

    def apply(self, **kwargs: object) -> None:
        document = self.document
        self.data = DocumentData()
        self._words: dict[str, list[int]] = {}
        self.files: dict[str, SourceFile | None] = {}
        self.paths: dict[str, str] = {}
        self._safe_sources: dict[str, bool] = {}
        self._source_root: Path | None = None
        self.source_encodings = dict(
            node["tracey_csv_encoding"]
            for node in document.findall(nodes.Element)
            if "tracey_csv_encoding" in node
        )
        #: ``id(scope element) -> definition index``.
        self.scopes: dict[int, int] = {}
        self.found: list[tuple[nodes.Element, Definition, _Anchor]] = []
        blocks = self.unwrap()
        domain = self.env.get_domain("tracey")
        docname = self.env.docname
        if not self.is_authored(Path(self.env.doc2path(docname))):
            return  # A virtual document of another extension (RSK-010).
        self.docname = docname
        self.snapshot(str(self.env.doc2path(docname)))
        for _, sources in blocks:
            for source in sources:
                if source.generated is None:
                    self.snapshot(source.path)
                else:
                    self.snapshot_generated(source.generated)
        for event in document.get(INCLUDES, []):
            if event.get("generated") is not None:
                self.snapshot_generated(event["generated"])
        self.vocabulary: Vocabulary = domain.vocabulary
        self.check_generated()
        from .adapters import PROBLEM

        for node in document.findall(nodes.Element):
            if PROBLEM in node:
                message, path, line = node[PROBLEM]
                self.report(
                    "unsupported_context", message, Location(self.display(path), line)
                )

        for block, sources in blocks:
            conditional = self.condition(block)
            block[ELIGIBLE] = not conditional
            anchors = [
                _Anchor(atom.node, block, sources[0], atom.text)
                for atom in atoms(block)
                if atom.kind == "anchor"
            ]
            self.check_anchors(block, anchors, conditional)
        self.finish_definitions()
        self.block_sources = {id(block): sources[0] for block, sources in blocks}
        self.row_subjects: dict[int, RowSubject] = {}
        for block, sources in blocks:
            if block[ELIGIBLE]:
                self.collect_text(block, sources[0])
        from .resources import collect_placements

        collect_placements(self)
        self.data.views = any(
            isinstance(node, nodes.Element) and node.tagname == "tracey_view"
            for node in document.findall()
        )
        for node in document.findall(nodes.Element):
            if node.tagname == "tracey_view" and node.get("kind") in {
                "report",
                "explorer",
            }:
                self.data.analysis_view = True
            if (
                node.tagname == "tracey_view"
                and node.get("kind") == "report"
                and "min-coverage" in node["options"]
            ):
                self.data.report_checks.append(
                    (
                        node["options"],
                        Location(
                            self.display(node.source or document["source"]),
                            node.line or 1,
                        ),
                    )
                )
        self.data.words = {word: tuple(flat) for word, flat in self._words.items()}
        domain.documents[docname] = self.data

    def is_authored(self, path: Path) -> bool:
        """Exclude documents that another extension keeps outside of the sources."""
        srcdir = Path(self.env.srcdir)
        real = Path(os.path.realpath(path))
        if real.is_relative_to(os.path.realpath(self.env.doctreedir)):
            return False
        return path.is_relative_to(srcdir) or real.is_relative_to(
            os.path.realpath(srcdir)
        )

    def unwrap(self) -> list[tuple[nodes.Element, list[_Source]]]:
        """Remove the transient nodes of the renderer and return their blocks."""
        blocks: dict[int, tuple[nodes.Element, list[_Source]]] = {}
        for node in list(self.document.findall(nodes.inline)):
            if CONTENT not in node:
                continue
            block = node.parent
            index = block.index(node)
            block[index : index + 1] = node.children
            blocks.setdefault(id(block), (block, []))[1].append(_Source(*node[CONTENT]))
        return list(blocks.values())

    # Positions

    def file(self, path: str) -> SourceFile | None:
        if path not in self.files:
            try:
                self.files[path] = SourceFile(
                    Path(path),
                    self.source_encodings.get(path, self.config.source_encoding),
                )
            except (OSError, LookupError):
                self.files[path] = None
        return self.files[path]

    def snapshot(self, path: str) -> None:
        """Keep the digest of every observed authored text source, not only anchors."""
        file = self.file(str(path))
        if file is not None:
            self.data.sources.setdefault(self.display(path), file.digest)
        else:
            self.report(
                "unsupported_context",
                "cannot snapshot authored source",
                Location(self.display(path), 1),
            )

    def snapshot_generated(self, origin: Generated) -> None:
        """Record actual local inputs observed by the native template adapter."""
        paths = {origin.data, origin.template, *origin.templates} - {None}
        if origin.directive == "datatemplate:dbm" and origin.data:
            paths.update(
                origin.data + suffix for suffix in (".db", ".dat", ".dir", ".pag")
            )
        for name in sorted(paths):
            path = Path(self.env.srcdir) / name
            relative = self.display(str(path))
            if relative not in self.data.sources and path.is_file():
                try:
                    with path.open("rb") as stream:
                        digest = hashlib.file_digest(stream, "sha256").hexdigest()
                except OSError:
                    self.report(
                        "unsupported_context",
                        f"cannot snapshot template input {name}",
                        origin.invocation,
                    )
                    continue
                self.data.sources[relative] = digest

    def display(self, path: str) -> str:
        """Return the path relative to the source directory, if possible."""
        path = os.fspath(path)  # Sphinx has its own type of paths
        if path not in self.paths:
            relative = path
            if os.path.isabs(path):
                with contextlib.suppress(ValueError):  # another drive on Windows
                    relative = os.path.relpath(path, self.env.srcdir)
            self.paths[path] = Path(relative).as_posix()
        return self.paths[path]

    def byte_position(self, source: _Source, row: int, column: int = 0):
        """Map one decoded character to its physical one-based line and zero-based column."""
        offset = (
            sum(len(part) + 1 for part in source.content.split("\n")[:row]) + column
        )
        if (
            source.coordinates is None
            or column < 0
            or offset >= len(source.coordinates)
        ):
            return None
        coordinate = source.coordinates[offset]
        file = self.file(source.path)
        if coordinate is None or file is None:
            return None
        prefix = file.data[file._bom : coordinate[0]].decode(file.encoding)
        lines = re.split(r"\r\n|\r|\n", prefix)
        return len(lines), len(lines[-1])

    def locate(self, source: _Source, row: int) -> tuple[int, int | None]:
        """Return the physical line and column where a content line starts."""
        if source.generated is not None:
            return source.line, None
        if source.coordinates is not None:
            return self.byte_position(source, row) or (source.line, None)
        lines = source.content.split("\n")
        file = self.file(source.path)
        if file is not None and row < len(lines):
            found = file.find_line(source.line + row, lines[row], source.cell)
            if found:
                return found
        return source.line + row, None

    def report(self, code: str, message: str, location: Location) -> None:
        self.data.diagnostics.append(Diagnostic(code, message, location))

    # Definitions

    def condition(self, node: nodes.Element) -> str | None:
        """Return the directive that makes this content builder-dependent."""
        while node is not None:
            if isinstance(node, addnodes.only) or node.tagname == "ifconfig":
                return node.tagname
            node = node.parent
        return None

    def anchor_location(self, anchor: _Anchor) -> tuple[Location, int, int | None]:
        _, row, column = anchor.node[ANCHOR]
        if anchor.source.coordinates is not None:
            physical = self.byte_position(anchor.source, row, column)
            if physical is not None:
                line, column = physical
                return (
                    Location(self.display(anchor.source.path), line, column + 1),
                    line,
                    column,
                )
            return (
                Location(self.display(anchor.source.path), anchor.source.line),
                anchor.source.line,
                None,
            )
        line, base = self.locate(anchor.source, row)
        if base is None:
            return Location(self.display(anchor.source.path), line), line, None
        content = anchor.source.content.split("\n")[row]
        if anchor.source.cell is not None:
            column += content.count("|", 0, column)  # "\|" is unescaped in cells
        return (
            Location(self.display(anchor.source.path), line, base + column + 1),
            line,
            base + column,
        )

    def check_anchors(
        self, block: nodes.Element, anchors: list[_Anchor], conditional: str | None
    ) -> None:
        for anchor in anchors:
            text = anchor.text
            location, line, column = self.anchor_location(anchor)
            identifier = parse_identifier(text[1:])
            if identifier is None:
                self.reject(
                    anchor,
                    "malformed_definition",
                    f"{text} is no valid definition: {explain_malformed(text)}",
                    location,
                )
                continue
            if AFTER_FOOTNOTE in anchor.node:
                self.reject(
                    anchor,
                    "misplaced_anchor",
                    f"{text} directly follows a footnote reference; put a space before "
                    "the caret, or escape the caret",
                    location,
                )
                continue
            if anchor.source.generated is not None and identifier.pending:
                self.reject(
                    anchor,
                    "unsupported_context",
                    "generated data-template definitions cannot request allocation",
                    location,
                )
                continue
            if conditional:
                self.reject(
                    anchor,
                    "unsupported_context",
                    f"{text} depends on '{conditional}'; items must exist in every "
                    "output",
                    location,
                )
                continue
            try:
                scope, kind, placement = self.find_scope(block, anchor, line)
            except _Rejected as exc:
                self.reject(anchor, exc.code, str(exc), location)
                continue
            file = self.file(anchor.source.path)
            span = (
                file.span(line, column, text) if file and column is not None else None
            )
            if anchor.source.coordinates is not None:
                from .csv_source import Field, exact_span

                _, row, col = anchor.node[ANCHOR]
                start = (
                    sum(
                        len(part) + 1
                        for part in anchor.source.content.split("\n")[:row]
                    )
                    + col
                )
                physical = (
                    exact_span(
                        file.data,
                        Field(anchor.source.content, anchor.source.coordinates),
                        start,
                        start + len(text),
                        file.encoding,
                    )
                    if file
                    else None
                )
                span = Span(*physical) if physical else None
                if span is None:
                    self.reject(
                        anchor,
                        "unsupported_context",
                        "CSV anchor does not have exact physical spelling",
                        location,
                    )
                    continue
            definition = Definition(
                identifier.text,
                self.docname,
                location,
                span,
                kind,
                placement,
                "",
                scope.line or line,
                None,
                generated=anchor.source.generated,
                marker_range=self.marker_range(anchor, file, span),
            )
            self.found.append((scope, definition, anchor))

    def check_generated(self) -> None:
        """Report the results of substitutions, which nobody authored (REQ-036)."""
        path = self.display(self.env.doc2path(self.docname))
        for node in self.document.findall(nodes.inline):
            if GENERATED in node:
                self.report(
                    "unsupported_context",
                    f"{node.astext()} is generated by a substitution; write it in the "
                    "source",
                    Location(path, node[GENERATED]),
                )
                node["classes"].append("tracey-invalid")
                del node[ANCHOR]

    def reject(
        self, anchor: _Anchor, code: str, message: str, location: Location
    ) -> None:
        self.report(code, message, location)
        anchor.node["classes"].append("tracey-invalid")

    def find_scope(self, block: nodes.Element, anchor: _Anchor, line: int) -> _Scope:
        """Apply the structural scope table to a syntactically valid anchor."""
        text = anchor.text
        content = [
            a
            for a in atoms(block)
            if a.kind != "break" and (a.text.strip() or a.kind == "object")
        ]
        others = [a for a in content if a.kind != "anchor"]
        position = next(i for i, a in enumerate(content) if a.node is anchor.node)
        leading = all(a.kind == "anchor" for a in content[:position])
        trailing = all(a.kind == "anchor" for a in content[position + 1 :])
        placement = "leading" if leading else "trailing"
        alone = not others
        if not leading and not trailing:
            raise _Rejected(
                "misplaced_anchor",
                (
                    f"{text} is inside of the text; move it to the beginning or the end of the "
                    "element, or escape the caret"
                ),
            )
        parent = block.parent
        if isinstance(block, nodes.title):
            return self.title_scope(parent, text, placement)
        if isinstance(block, nodes.caption):
            if isinstance(parent, nodes.figure):
                return _Scope(parent, "figure", placement)
            if isinstance(parent, nodes.container):
                return _Scope(parent, "listing", placement)
            raise self.unsupported(text, parent)
        if isinstance(block, nodes.term) and isinstance(
            parent, nodes.definition_list_item
        ):
            return _Scope(parent, "definition", placement)
        if isinstance(block, nodes.rubric) and isinstance(parent, nodes.container):
            component = parent.get("design_component")
            if component in {"dropdown", "tab-item"}:
                return _Scope(parent, component, placement)
        if (
            isinstance(parent, nodes.container)
            and parent.get("design_component") == "card-title"
        ):
            component = parent.parent
            while isinstance(component, nodes.container):
                if component.get("design_component") == "card":
                    return _Scope(component, "card", placement)
                component = component.parent
        if not isinstance(block, nodes.paragraph):
            raise self.unsupported(text, block)
        first = parent.index(block) == 0
        if isinstance(parent, nodes.entry):
            return self.row_scope(block, anchor, line, leading, trailing, placement)
        if isinstance(parent, nodes.list_item) and first:
            return _Scope(parent, "list-item", placement)
        if isinstance(parent, nodes.block_quote):
            body = [c for c in parent.children if not isinstance(c, nodes.attribution)]
            if first or (trailing and not alone and body[-1] is block):
                return _Scope(parent, "blockquote", placement)
        if isinstance(parent, nodes.footnote) and all(
            isinstance(c, nodes.label) for c in parent.children[: parent.index(block)]
        ):
            return _Scope(parent, "footnote", placement)
        if alone:
            from .adapters import GRID_DETACHED

            if (
                block.get(GRID_DETACHED)
                and isinstance(parent, nodes.container)
                and parent.get("design_component") == "grid-item"
            ):
                return _Scope(parent, "grid-item", "detached")
            return self.detached_scope(block, text)
        return _Scope(block, "paragraph", placement)

    def title_scope(self, parent: nodes.Element, text: str, placement: str) -> _Scope:
        if isinstance(parent, nodes.section):
            root = parent.parent
            if isinstance(root, nodes.document):
                sections = [c for c in root.children if isinstance(c, nodes.section)]
                if sections == [parent]:
                    return _Scope(root, "document", placement)
            return _Scope(parent, "section", placement)
        if isinstance(parent, nodes.table):
            return _Scope(parent, "table", placement)
        if isinstance(parent, nodes.Admonition | nodes.topic | nodes.sidebar):
            return _Scope(parent, "admonition", placement)
        raise self.unsupported(text, parent)

    def row_scope(
        self,
        block: nodes.Element,
        anchor: _Anchor,
        line: int,
        leading: bool,
        trailing: bool,
        placement: str,
    ) -> _Scope:
        """Accept the outer boundaries of the first and the last cell only."""
        entry, row, text = block.parent, block.parent.parent, anchor.text
        if isinstance(row.parent, nodes.thead):
            raise _Rejected(
                "misplaced_anchor",
                (
                    f"{text} is in a table header, which is no item; use the caption or a "
                    "separate line after the table"
                ),
            )
        paragraphs = [c for c in entry.children if not isinstance(c, _INVISIBLE)]
        if leading and entry is row[0] and paragraphs[0] is block:
            pass
        elif trailing and entry is row[-1] and paragraphs[-1] is block:
            placement = "trailing"
        else:
            raise _Rejected(
                "misplaced_anchor",
                (f"{text} must start the first cell or end the last cell of its row"),
            )
        file = self.file(anchor.source.path)
        if anchor.source.cell is not None and file and "|" not in file.line(line):
            raise _Rejected(
                "ambiguous_scope",
                (
                    f"{text} continues the table as a row; insert a blank line before it to "
                    "identify the table"
                ),
            )
        return _Scope(row, "row", placement)

    def detached_scope(self, block: nodes.Element, text: str) -> _Scope:
        """Attach a separate anchor backwards to a structured element only."""
        siblings = block.parent.children
        index = siblings.index(block)
        previous = siblings[index - 1] if index else None
        if isinstance(previous, nodes.container) and previous.get(
            "tracey_unknown_wrapper"
        ):
            raise self.unsupported(text, previous)
        if isinstance(previous, nodes.container):
            kind = previous.get("design_component")
            if kind in {
                "card",
                "dropdown",
                "tab-set",
                "tab-item",
                "grid-container",
                "grid-item",
            }:
                return _Scope(
                    previous, "grid" if kind == "grid-container" else kind, "detached"
                )
        for type_, kind in _STRUCTURED:
            if isinstance(previous, type_):
                return _Scope(previous, kind, "detached")
        if isinstance(previous, nodes.comment | nodes.target):
            raise _Rejected(
                "ambiguous_scope",
                (
                    f"{text} is separated from the preceding element by a comment or a target"
                ),
            )
        if isinstance(previous, nodes.Element) and previous.tagname in {
            "plantuml",
            "mermaid",
        }:
            return _Scope(previous, "figure", "detached")
        raise _Rejected(
            "stray_identifier",
            (
                f"{text} stands alone and is not attached to anything; put it at the beginning or "
                "the end of its paragraph or heading"
            ),
        )

    @staticmethod
    def unsupported(text: str, node: nodes.Element) -> _Rejected:
        return _Rejected(
            "unsupported_context", f"{text} cannot identify a {node.tagname} element"
        )

    def marker_range(self, anchor, file, span):
        if (
            file is None
            or anchor.source.generated is not None
            or not self.safe_source(anchor.source.path)
        ):
            return None
        region = file.physical_range(self.display(anchor.source.path), span)
        if region is None:
            return None
        if anchor.source.coordinates is not None:
            return self.with_placement(region, anchor.block)
        witness = self.source_witness(anchor.block, anchor.source.path)
        _, row, column = anchor.node[ANCHOR]
        content = anchor.source.content.split("\n")[row]
        base = exact_inline_base(
            file.line(region.start_line), content, anchor.source.cell
        )
        if anchor.source.cell is not None:
            column += content.count("|", 0, column)
        if (
            witness
            and witness[2] <= region.start_line < witness[3]
            and base is not None
            and region.start_column == base + column + 1
        ):
            return self.with_placement(region, anchor.block)
        return None

    def source_witness(self, node, path):
        while node is not None and not isinstance(node, nodes.document):
            witness = (
                node.get(SOURCE_LINES) if isinstance(node, nodes.Element) else None
            )
            if witness and witness[0] == path:
                file = self.file(path)
                if file is not None and file.digest == witness[1]:
                    return witness
            node = node.parent
        return None

    def source_context(self, node):
        while node is not None:
            if isinstance(node, nodes.Element) and SOURCE_CONTEXT in node:
                return node[SOURCE_CONTEXT]
            node = node.parent
        return ()

    def safe_source(self, path):
        """Certify the path of a document-local observed source snapshot.

        Collection reuses the already observed bytes. Source-version/export
        checks and allocation independently recheck physical paths and bytes.
        This cache never grants authority to read new bytes or write a file.
        """
        if path not in self._safe_sources:
            try:
                physical = Path(path).absolute()
                if self._source_root is None:
                    self._source_root = Path(self.env.srcdir).resolve()
                self._safe_sources[path] = (
                    physical.is_relative_to(self._source_root)
                    and physical.resolve() == physical
                )
            except (OSError, ValueError):
                self._safe_sources[path] = False
        return self._safe_sources[path]

    def witnessed_lines(self, witness):
        if not witness:
            return None
        path, digest, first, stop = witness[:4]
        file = self.file(path)
        if file is None or file.digest != digest or not self.safe_source(path):
            return None
        self.snapshot(path)
        return file.line_range(
            self.display(path), first, min(stop, len(file.lines) + 1)
        )

    def include_placements(self, chain):
        events = self.document.get(INCLUDES, [])
        return tuple(
            r
            for i in chain
            if (r := self.witnessed_lines(events[i]["invocation"])) is not None
        )

    def with_placement(self, region, node):
        return replace(
            region, placements=self.include_placements(self.source_context(node))
        )

    def ordered_fragments(
        self, primary, file, chain, definition, scope, fragments=None
    ):
        """Splice native include observations at the invocation's byte boundary.

        Each physical slice stays in its own file. Repeated placements are
        retained, including nested placement chains.
        """
        events = self.document.get(INCLUDES, [])
        if fragments is None:
            fragments = []
        cursor = primary.span.start
        placements = self.include_placements(chain)
        members = {id(child) for child in scope.findall(nodes.Element)}

        def append_segment(start, end):
            if start < end:
                region = file.physical_range(primary.path, Span(start, end))
                if region:
                    fragments.append(replace(region, placements=placements))

        for index, event in enumerate(events):
            if event["parent"] != chain:
                continue
            invocation = self.witnessed_lines(event["invocation"])
            if not invocation or invocation.path != primary.path:
                continue
            if not primary.span.start <= invocation.span.start < primary.span.end:
                continue
            split = invocation.span.end
            if not cursor <= split <= primary.span.end:
                definition.scope_status = "partial"
                definition.scope_unavailable += (
                    {
                        "kind": "include",
                        "afterFragment": len(fragments),
                        "path": invocation.path,
                        "line": invocation.start_line,
                    },
                )
                continue
            append_segment(cursor, split)
            cursor = split
            child_chain = (*chain, index)
            if event.get("generated"):
                generated = event["generated"]
                definition.scope_status = "partial"
                definition.scope_unavailable += (
                    {
                        "kind": "generated",
                        "afterFragment": len(fragments),
                        "path": invocation.path,
                        "line": invocation.start_line,
                        "directive": generated.directive,
                        "data": generated.data,
                        "template": generated.template,
                        "templates": list(generated.templates),
                    },
                )
                continue
            included = self.witnessed_lines(event["source"])
            included_file = self.file(event["source"][0]) if event["source"] else None
            if event.get("bytes"):
                path, digest, start, end = event["bytes"]
                included_file = self.file(path)
                if (
                    included_file is not None
                    and included_file.digest == digest
                    and self.safe_source(path)
                ):
                    included = included_file.physical_range(
                        self.display(path), Span(start, end)
                    )
                    self.snapshot(path)
            # An included heading can change the native section structure.
            # Do not claim a whole included extent unless it belongs here.
            escapes = any(
                n.get(SOURCE_CONTEXT) == child_chain and id(n) not in members
                for n in self.document.findall(nodes.Element)
            )
            if included is None or escapes:
                definition.scope_status = "partial"
                definition.scope_unavailable += (
                    {
                        "kind": "include",
                        "afterFragment": len(fragments),
                        "path": invocation.path,
                        "line": invocation.start_line,
                    },
                )
            else:
                self.ordered_fragments(
                    included, included_file, child_chain, definition, scope, fragments
                )
        append_segment(cursor, primary.span.end)
        return fragments

    def cross_source_section(self, scope, definition):
        """Slice the expanded physical stream using native section boundaries.

        An included heading can end an outer section and its new section can
        continue after return to the including document. Native ancestry, not
        the file of the heading, determines the next exclusive boundary.
        """
        headings = list(self.document.findall(nodes.section))
        if not any(self.source_context(node) for node in headings):
            return False
        if not hasattr(self, "_expanded_scope_stream"):
            witness = self.document.get(SOURCE_LINES)
            primary = self.witnessed_lines(witness)
            if primary is None:
                self._expanded_scope_stream = None
            else:
                whole = replace(
                    definition,
                    scope_status="exact",
                    scope_ranges=(),
                    scope_unavailable=(),
                )
                file = self.file(witness[0])
                fragments = self.ordered_fragments(
                    primary, file, (), whole, self.document
                )
                self._expanded_scope_stream = (fragments, whole.scope_unavailable)
        if self._expanded_scope_stream is None:
            return True  # Never assert exactness across unwitnessed boundaries.
        fragments, gaps = self._expanded_scope_stream

        def boundary(node):
            witness = node.get(SOURCE_LINES)
            if not witness:
                return None
            heading = self.witnessed_lines(witness)
            if heading is None:
                return None
            placements = self.include_placements(self.source_context(node))
            matches = [
                (index, heading.span.start)
                for index, region in enumerate(fragments)
                if region.path == heading.path
                and region.sha256 == heading.sha256
                and region.placements == placements
                and region.span.start <= heading.span.start < region.span.end
            ]
            return matches[0] if len(matches) == 1 else None

        first = boundary(scope)
        descendants = {id(child) for child in scope.findall(nodes.section)}
        index = headings.index(scope)
        following = next(
            (h for h in headings[index + 1 :] if id(h) not in descendants), None
        )
        last = boundary(following) if following is not None else (len(fragments), 0)
        if first is None or last is None or first >= last:
            return True
        start_index, start_byte = first
        end_index, end_byte = last
        selected = []
        selected_gaps = []
        for i in range(start_index, min(end_index + 1, len(fragments))):
            region = fragments[i]
            if i > start_index:
                selected_gaps.extend(
                    {**g, "afterFragment": len(selected)}
                    for g in gaps
                    if g["afterFragment"] == i
                )
            start = start_byte if i == start_index else region.span.start
            end = end_byte if i == end_index else region.span.end
            if start >= end:
                continue
            file = self.file(str(Path(self.env.srcdir) / region.path))
            if file is None or file.digest != region.sha256:
                return True
            if i == end_index:
                # Exclude separator blank lines immediately before the next heading.
                cut = file.physical_range(region.path, Span(start, end))
                if cut is not None:
                    trimmed = file.line_range(region.path, cut.start_line, cut.end_line)
                    if trimmed is not None:
                        end = min(end, trimmed.span.end)
            if start >= end:
                continue
            mapped = file.physical_range(region.path, Span(start, end))
            if mapped is None:
                return True
            selected.append(replace(mapped, placements=region.placements))
        if end_index == len(fragments):
            selected_gaps.extend(
                {**g, "afterFragment": len(selected)}
                for g in gaps
                if g["afterFragment"] == end_index
            )
        if selected:
            definition.scope_ranges = tuple(selected)
            definition.scope_unavailable = tuple(selected_gaps)
            definition.scope_status = "partial" if selected_gaps else "exact"
        return True

    def scope_provenance(self, scope, definition):
        """REQ-056: Native structural token map, never a reconstructed doctree."""
        if definition.generated is not None:
            definition.scope_status = "generated"
            return
        byte_witness = scope.get("tracey_source_bytes")
        if byte_witness:
            path, digest, start, end = byte_witness
            file = self.file(path)
            if file is not None and file.digest == digest and self.safe_source(path):
                region = file.physical_range(self.display(path), Span(start, end))
                if region:
                    definition.scope_ranges = (self.with_placement(region, scope),)
                    definition.scope_status = "exact"
            return
        witness = scope.get(SOURCE_LINES)
        if not witness:
            return
        path, digest, first, stop, context_start, context_end = witness
        file = self.file(path)
        if file is None or file.digest != digest or not self.safe_source(path):
            return
        if isinstance(scope, nodes.section):
            if self.cross_source_section(scope, definition):
                return
            # A native heading map contains its heading only. Its section ends
            # at the next non-descendant heading in the same parser context.
            descendants = {id(child) for child in scope.findall(nodes.section)}
            stop = min(context_end, len(file.lines) + 1)
            for other in self.document.findall(nodes.section):
                if id(other) in descendants or other is scope:
                    continue
                candidate = other.get(SOURCE_LINES)
                if (
                    candidate
                    and candidate[:2] == witness[:2]
                    and candidate[4:] == witness[4:]
                    and self.source_context(other) == self.source_context(scope)
                    and first < candidate[2] < stop
                ):
                    stop = candidate[2]
        elif isinstance(scope, nodes.definition_list_item):
            for child in scope.children:
                candidate = (
                    child.get(SOURCE_LINES)
                    if isinstance(child, nodes.Element)
                    else None
                )
                if candidate and candidate[:2] == witness[:2]:
                    stop = max(stop, candidate[3])
        # Markdown-it may include a final empty/synthetic line in the map.
        stop = min(stop, len(file.lines) + 1)
        primary = file.line_range(self.display(path), first, stop)
        if primary is None:
            return
        definition.scope_status = "exact"
        definition.scope_ranges = tuple(
            self.ordered_fragments(
                primary, file, self.source_context(scope), definition, scope
            )
        )

    def finish_definitions(self) -> None:
        """Reject competing anchors and determine the structural hierarchy."""
        groups: dict[int, list[tuple[nodes.Element, Definition, _Anchor]]] = {}
        for item in self.found:
            groups.setdefault(id(item[0]), []).append(item)
        for group in groups.values():
            scope, definition, anchor = group[0]
            if len(group) > 1:
                first = definition.location
                for _, other, other_anchor in group:
                    self.reject(
                        other_anchor,
                        "multiple_definitions",
                        f"^{other.id} is one of {len(group)} anchors of the same "
                        f"{other.kind}, which starts at line {first.line}",
                        other.location,
                    )
                self.scopes[id(scope)] = NO_OWNER
                continue
            self.scopes[id(scope)] = len(self.data.definitions)
            self.data.definitions.append(definition)
            pending = parse_identifier(definition.id).pending
            visible = marker(anchor.text, self.config)
            anchor.node["classes"] += visible["classes"]
            anchor.node["tracey_identifier"] = visible.get("tracey_identifier", "")
            anchor.node[:] = visible.children
            if not pending:
                scope.setdefault(DESTINATIONS, []).append(
                    len(self.data.definitions) - 1
                )
        for scope, definition, anchor in self.found:
            if self.scopes[id(scope)] != NO_OWNER:
                owner = self.owner(scope.parent)
                definition.parent = None if owner == NO_OWNER else owner
                definition.title = self.describe(scope, definition, anchor)
                self.scope_provenance(scope, definition)
                if definition.scope_status == "unavailable":
                    definition.scope_unavailable = (
                        {
                            "kind": "unavailable",
                            "reason": "native-scope-unwitnessed",
                            "afterFragment": 0,
                        },
                    )

    def owner(self, node: nodes.Element | None) -> int | None:
        """Return the innermost identified scope (REQ-015)."""
        while node is not None:
            if id(node) in self.scopes:
                return self.scopes[id(node)]
            node = node.parent
        return None

    def describe(
        self, scope: nodes.Element, definition: Definition, anchor: _Anchor
    ) -> str:
        """Return a short title for indexes and tooltips."""
        source: nodes.Element | None = anchor.block
        if definition.kind == "row":
            texts = [
                "" if self.predicate(scope, index) else self.plain(entry)
                for index, entry in enumerate(scope.children)
            ]
            return _shorten(next(filter(None, texts), ""))
        if definition.placement == "detached":
            source = next(
                (
                    n
                    for n in scope.children
                    if isinstance(n, nodes.title | nodes.caption)
                ),
                None,
            )
        return _shorten(self.plain(source) if source is not None else "")

    def plain(self, node: nodes.Element) -> str:
        """Return the text without anchors."""
        parts = []
        for child in node.findall(nodes.Text):
            parent = child.parent
            if not (
                isinstance(parent, nodes.Element) and parent.get(ANCHOR)
            ) and not isinstance(parent, nodes.raw):
                parts.append(str(child))
        return " ".join("".join(parts).split())

    # References and declarations

    def collect_text(self, block: nodes.Element, source: _Source) -> None:
        owner = self.owner(block)
        index = len(self.data.blocks)
        self.data.blocks.append(
            Block(self.display(source.path), owner, generated=source.generated)
        )
        rows: list[tuple[str, dict[int, Mention]]] = [("", {})]
        finders: dict[int, tuple[LineFinder, int, int | None]] = {}
        contents = source.content.split("\n")
        masked_contents = []
        start = 0
        for content in contents:
            masked = list(content)
            for a, b in source.protected:
                left, right = max(0, a - start), min(len(content), b - start)
                if left < right:
                    masked[left:right] = "\0" * (right - left)
            masked_contents.append("".join(masked))
            start += len(content) + 1
        for atom in atoms(block):
            text, mentions = rows[-1]
            row = len(rows) - 1
            if atom.kind == "break":
                rows.append(("", {}))
            elif atom.kind == "text":
                for position, word in scan_references(atom.text):
                    if row not in finders:
                        line, base = self.locate(source, row)
                        content = masked_contents[row] if row < len(contents) else ""
                        finders[row] = LineFinder(content), line, base
                    finder, line, base = finders[row]
                    column = finder.find(word)
                    if source.coordinates is not None:
                        physical = self.byte_position(source, row, column)
                        if physical is not None:
                            line, column = physical
                            column += 1
                        else:
                            column = 0
                    else:
                        column = 0 if base is None else base + column + 1
                    self._words.setdefault(word, []).extend((index, line, column))
                    mentions[len(text) + position] = Mention(word, index, line, column)
                rows[-1] = (text + atom.text, mentions)
            elif atom.kind == "object":
                rows[-1] = (text + OPAQUE, mentions)
        file = self.file(source.path) if source.generated is None else None
        if file is not None and self.safe_source(source.path):
            path = self.display(source.path)
            range_context = None
            for row, (_, found) in enumerate(rows):
                if row >= len(contents):
                    continue
                content = contents[row]
                line, _ = self.locate(source, row)
                witness = self.source_witness(block, source.path)
                base = exact_inline_base(file.line(line), content, source.cell)
                if not found:
                    continue
                indexed = (
                    finders[row][0].exact_positions
                    if row in finders
                    else exact_word_offsets(masked_contents[row])
                )
                by_word: dict[str, list[Mention]] = {}
                for mention in found.values():
                    by_word.setdefault(mention.word, []).append(mention)
                for word, mentions in by_word.items():
                    columns = indexed.get(word, [])
                    if len(columns) != len(mentions):
                        continue
                    for mention, column in zip(mentions, columns, strict=True):
                        span = None
                        coordinates = None
                        if source.coordinates is not None:
                            from .csv_source import Field, exact_span

                            offset = (
                                sum(len(part) + 1 for part in contents[:row]) + column
                            )
                            physical = exact_span(
                                file.data,
                                Field(source.content, source.coordinates),
                                offset,
                                offset + len(word),
                                file.encoding,
                            )
                            span = Span(*physical) if physical else None
                            coordinates = file.range_coordinates(span)
                        elif (
                            witness
                            and witness[2] <= line < witness[3]
                            and base is not None
                        ):
                            if source.cell is not None:
                                column += content.count("|", 0, column)
                            span, coordinates = file.inline_witness(
                                line, base + column, word
                            )
                        if coordinates is not None:
                            if range_context is None:
                                placements = self.include_placements(
                                    self.source_context(block)
                                )
                                range_context = self.data.mention_ranges.context(
                                    path, file.digest, file.encoding, placements
                                )
                            self.data.mention_ranges.record(
                                mention, range_context, coordinates, span
                            )
        self.collect_row_subject(block, rows)
        header, in_row = self.column_header(block)
        if header:
            row_subject, header_location = self.cell_context(block, in_row)
            self.cell_statement(
                index, source, header, in_row, rows, row_subject, header_location
            )
        elif isinstance(block, nodes.paragraph):
            text = ""
            mentions = {}
            for number, (part, found) in enumerate(rows):
                if number:
                    text += "\n"
                mentions.update({len(text) + pos: m for pos, m in found.items()})
                text += part
            for offset, declaration in self.vocabulary.prose(text):
                endpoints = [*filter(None, [declaration.subject]), *declaration.targets]
                matched = {
                    pos: mentions[offset + pos]
                    for pos, word in endpoints
                    if offset + pos in mentions and mentions[offset + pos].word == word
                }
                if len(matched) == len(endpoints):
                    line = next(iter(matched.values())).line
                    self.add_statement(index, line, None, declaration, matched, in_row)

    def add_statement(
        self,
        index,
        line,
        header,
        declaration,
        mentions,
        in_row,
        row_subject=None,
        header_location=None,
    ) -> None:
        subject = declaration.subject and mentions[declaration.subject[0]]
        targets = tuple(mentions[position] for position, _ in declaration.targets)
        first = min(filter(None, [subject, *targets]), key=lambda m: (m.line, m.column))
        self.data.statements.append(
            Statement(
                index,
                line,
                first.column,
                header,
                declaration.predicate,
                subject or None,
                targets,
                None,
                in_row,
                row_subject,
                header_location,
            )
        )

    def collect_row_subject(self, block, rows) -> None:
        """Observe the first cell before processing later typed cells (REQ-053)."""
        entry = block.parent
        if not isinstance(entry, nodes.entry) or not isinstance(
            entry.parent, nodes.row
        ):
            return
        row = entry.parent
        if (
            not isinstance(row.parent, nodes.tbody)
            or row.index(entry) != 0
            or id(row) in self.scopes
        ):
            return
        mentions = tuple(m for _, found in rows for m in found.values())
        text = " ".join(part for part, _ in rows).strip()
        exact = (
            len(entry.children) == 1
            and len(mentions) == 1
            and text == mentions[0].word
            and parse_identifier(text) is not None
        )
        previous = self.row_subjects.get(id(row))
        if previous:
            self.row_subjects[id(row)] = RowSubject(previous.mentions + mentions, False)
        else:
            self.row_subjects[id(row)] = RowSubject(mentions, exact)

    def cell_context(self, block, in_row):
        """Get the first-cell candidate and native header provenance."""
        entry = block.parent
        row = entry.parent
        column = row.index(entry)
        candidate = None if in_row or not column else self.row_subjects.get(id(row))
        header = self.header_entry(row, column)
        if header is not None:
            for child in header.findall(nodes.Element):
                source = self.block_sources.get(id(child))
                if source is not None:
                    line, base = self.locate(source, 0)
                    return candidate, Location(
                        self.display(source.path), line, 0 if base is None else base + 1
                    )
        return candidate, None

    def column_header(self, block: nodes.Element) -> tuple[Predicate | None, bool]:
        """Return the predicate of the column and whether the row is an item."""
        entry = block.parent
        if not isinstance(entry, nodes.entry) or not isinstance(
            entry.parent.parent, nodes.tbody
        ):
            return None, False
        row = entry.parent
        return self.predicate(row, row.index(entry)), id(row) in self.scopes

    def header_entry(self, row: nodes.row, column: int) -> nodes.entry | None:
        """Return the native header entry for a column."""
        group = row.parent.parent
        head = next((c for c in group.children if isinstance(c, nodes.thead)), None)
        if head is None or not head.children or column >= len(head.children[-1]):
            return None
        return head.children[-1][column]

    def predicate(self, row: nodes.row, column: int) -> Predicate | None:
        """Return the relationship that the header of a column declares."""
        entry = self.header_entry(row, column)
        return self.vocabulary.find(self.plain(entry)) if entry is not None else None

    def cell_statement(
        self, index, source, header, in_row, rows, row_subject, header_location
    ) -> None:
        """Interpret a cell below a relationship header (REQ-018)."""
        text = ""
        mentions: dict[int, Mention] = {}
        for part, found in rows:
            text += " " if text else ""
            mentions.update({len(text) + position: m for position, m in found.items()})
            text += part
        if text.strip() in EMPTY_CELLS:
            return
        declaration = self.vocabulary.parse(text)
        if declaration:
            line = declaration.targets and mentions[declaration.targets[0][0]].line
            self.add_statement(
                index,
                line,
                header,
                declaration,
                mentions,
                in_row,
                row_subject,
                header_location,
            )
        else:
            line, _ = self.locate(source, 0)
            self.data.statements.append(
                Statement(
                    index,
                    line,
                    0,
                    header,
                    None,
                    None,
                    (),
                    _shorten(text.replace(OPAQUE, "\N{HORIZONTAL ELLIPSIS}").strip()),
                    in_row,
                    row_subject,
                    header_location,
                )
            )


def _shorten(text: str) -> str:
    if len(text) <= _TITLE_LENGTH:
        return text
    return text[: _TITLE_LENGTH - 1].rsplit(" ", 1)[0] + "\N{HORIZONTAL ELLIPSIS}"


class Destinations(SphinxTransform):
    """Give scopes native link targets that distinguish case (REQ-023, DD-09).

    It runs after translation, which replaces the inline content, and before
    the collectors, which copy titles and section identifiers.
    """

    default_priority = 875

    def apply(self, **kwargs: object) -> None:
        data = self.env.get_domain("tracey").documents.get(self.env.docname)
        for node in list(self.document.findall(nodes.Element)):
            for index in node.attributes.pop(DESTINATIONS, ()):
                definition = data.definitions[index]
                definition.anchor = self.unique(definition.id)
                self.place(node, definition.anchor)

    def unique(self, name: str) -> str:
        """Avoid native identifiers, which are always in lower case."""
        while name in self.document.ids:
            name = f"tracey-{name}"
        return name

    def place(self, scope: nodes.Element, name: str) -> None:
        if isinstance(scope, nodes.document):
            scope = next(c for c in scope.children if isinstance(c, nodes.section))
        native = (nodes.section, nodes.figure, nodes.table, nodes.literal_block)
        if isinstance(scope, native) or "literal-block-wrapper" in scope.get(
            "classes", ()
        ):
            scope["ids"].append(name)
            self.document.ids[name] = scope  # used by native numbered references
            return
        target = nodes.target("", "", ids=[name])
        self.document.ids[name] = target
        if isinstance(
            scope,
            nodes.row
            | nodes.list_item
            | nodes.definition_list_item
            | nodes.footnote
            | nodes.paragraph,
        ):
            text = next(
                n
                for n in scope.findall(nodes.TextElement)
                if not isinstance(n, nodes.label)
            )
            text.insert(0, target)
        else:
            scope.parent.insert(scope.parent.index(scope), target)
