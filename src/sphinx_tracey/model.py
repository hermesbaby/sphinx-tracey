"""Picklable facts about single documents and the resolved project model.

Reading a document produces a :class:`DocumentData`, which depends on nothing
but its sources and the configuration. Everything that needs the complete
corpus is derived afterwards in :mod:`sphinx_tracey.registry` (REQ-037, DD-13).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import NamedTuple

from .diagnostics import UNSAFE, Diagnostic, Location
from .relationships import Predicate
from .syntax import Identifier

#: The owner of a block inside a scope whose definition is invalid or pending.
NO_OWNER = -1


class Span(NamedTuple):
    """The exact bytes of an anchor in its physical file (REQ-011)."""

    start: int
    end: int


@dataclass(frozen=True, slots=True)
class PhysicalRange:
    """A byte-witnessed half-open range in an observed authored source."""

    path: str
    sha256: str
    encoding: str
    start_line: int
    start_column: int
    end_line: int
    end_column: int
    span: Span
    placements: tuple[PhysicalRange, ...] = ()


@dataclass(slots=True)
class Definition:
    """A valid anchor with its structural scope (REQ-003)."""

    id: str
    docname: str
    location: Location
    #: ``None`` if the token could not be found in the physical file.
    span: Span | None
    #: The kind of the structural element, e.g. ``section`` or ``row``.
    kind: str
    placement: str
    title: str
    scope_line: int
    #: Index of the closest enclosing definition in the same document.
    parent: int | None
    #: The destination in the rendered document.
    anchor: str = ""
    generated: Generated | None = None
    marker_range: PhysicalRange | None = None
    scope_ranges: tuple[PhysicalRange, ...] = ()
    scope_status: str = "unavailable"
    scope_unavailable: tuple[dict, ...] = ()


class Generated(NamedTuple):
    """Provenance of native data-template output; not an editable span."""

    directive: str
    invocation: Location
    data: str | None
    template: str | None
    templates: tuple[str, ...] = ()


class Placement(NamedTuple):
    """An effective native image placement in an authored document."""

    path: str
    location: Location
    ordinal: int
    owner: int | None
    format: str | None = None
    content: str | None = None
    first_line: int = 1


class Resource(NamedTuple):
    """Physical label and its effective document placement."""

    path: str
    digest: str
    locator: str
    placement: Location
    ordinal: int
    document: str


class Block(NamedTuple):
    """A paragraph, title, caption or term with text that can contain references."""

    path: str
    #: Index of the innermost definition or ``None``.
    owner: int | None
    resource: Resource | None = None
    generated: Generated | None = None


class Mention(NamedTuple):
    """A complete identifier-shaped word in eligible text."""

    word: str
    block: int
    line: int
    column: int


class RowSubject(NamedTuple):
    """Eligible first-cell mentions, independent of structural ownership."""

    mentions: tuple[Mention, ...]
    exact: bool


class Statement(NamedTuple):
    """A possible relationship declaration in a line or a table cell."""

    block: int
    line: int
    column: int
    #: The predicate of the column header.
    header: Predicate | None
    predicate: Predicate | None
    subject: Mention | None
    targets: tuple[Mention, ...]
    #: The text of a nonempty cell that is no declaration.
    invalid: str | None
    #: The cell belongs to a row that is an item.
    in_row: bool
    row_subject: RowSubject | None = None
    header_location: Location | None = None


@dataclass(slots=True)
class MentionRanges:
    """Compact byte witnesses; reconstruct complete ranges only for resolved facts."""

    contexts: list[tuple[str, str, str, tuple[PhysicalRange, ...]]] = field(
        default_factory=list
    )
    indexes: dict[tuple[str, str, str, tuple[PhysicalRange, ...]], int] = field(
        default_factory=dict
    )
    records: dict[Mention, tuple[int, ...]] = field(default_factory=dict)

    def context(self, path, digest, encoding, placements) -> int:
        key = path, digest, encoding, placements
        if key not in self.indexes:
            self.indexes[key] = len(self.contexts)
            self.contexts.append(key)
        return self.indexes[key]

    def record(self, mention: Mention, context: int, coordinates, span: Span) -> None:
        self.records[mention] = (context, *coordinates, *span)

    def get(self, mention: Mention) -> PhysicalRange | None:
        value = self.records.get(mention)
        if value is None:
            return None
        context, first_line, first_column, last_line, last_column, start, end = value
        path, digest, encoding, placements = self.contexts[context]
        return PhysicalRange(
            path,
            digest,
            encoding,
            first_line,
            first_column,
            last_line,
            last_column,
            Span(start, end),
            placements,
        )


@dataclass(slots=True)
class DocumentData:
    """Everything that reading one document yields."""

    definitions: list[Definition] = field(default_factory=list)
    blocks: list[Block] = field(default_factory=list)
    #: ``word -> (block, line, column, block, line, column, ...)``; compact,
    #: because nearly every word is an identifier by its grammar.
    words: dict[str, tuple[int, ...]] = field(default_factory=dict)
    statements: list[Statement] = field(default_factory=list)
    mention_ranges: MentionRanges = field(default_factory=MentionRanges)
    diagnostics: list[Diagnostic] = field(default_factory=list)
    #: ``path -> SHA-256`` of observed authored/semantic source inputs (REQ-013).
    sources: dict[str, str] = field(default_factory=dict)
    #: The document contains generated views.
    views: bool = False
    placements: list[Placement] = field(default_factory=list)
    translation_changes: list[tuple[int, str, str, int]] = field(default_factory=list)
    report_checks: list[tuple[dict, Location]] = field(default_factory=list)
    analysis_view: bool = False

    def mentions(self, word: str) -> list[Mention]:
        flat = self.words[word]
        return [Mention(word, *flat[i : i + 3]) for i in range(0, len(flat), 3)]


@dataclass(frozen=True, slots=True)
class External:
    """An item of another project (REQ-031)."""

    id: str
    project: str
    branch: str
    kind: str
    title: str
    uri: str | None


@dataclass(frozen=True, slots=True)
class Occurrence:
    """An authored reference (REQ-014)."""

    target: str
    docname: str
    location: Location
    #: The innermost item that contains the reference (REQ-015).
    owner: str | None
    #: ``resolved``, ``undefined`` or ``ambiguous``.
    status: str
    #: The declared relationship type, or ``None`` for an ordinary mention.
    relationship: str | None = None
    resource: Resource | None = None
    generated: Generated | None = None
    physical_range: PhysicalRange | None = None


@dataclass(frozen=True, slots=True)
class Evidence:
    """Where and how a relationship was authored (REQ-017)."""

    location: Location | None
    phrase: str
    direction: str
    resource: Resource | None = None
    generated: Generated | None = None
    subject_location: Location | None = None
    header_location: Location | None = None
    physical_range: PhysicalRange | None = None
    docname: str = ""
    subject: str | None = None
    declaring_project: str | None = None
    revision: str | None = None
    remote_occurrence: str | None = None


class Edge(NamedTuple):
    """A canonical directed relationship."""

    source: str
    type: str
    target: str


@dataclass(slots=True)
class Item:
    """A resolvable identity, local or external."""

    identifier: Identifier
    kind: str
    title: str
    definition: Definition | None = None
    external: External | None = None
    parent: str | None = None

    @property
    def id(self) -> str:
        return self.identifier.text


@dataclass(slots=True)
class Model:
    """The semantic model of the project, independent of any builder (REQ-025)."""

    items: dict[str, Item] = field(default_factory=dict)
    pending: list[Definition] = field(default_factory=list)
    #: Identities without an unambiguous target.
    ambiguous: frozenset[str] = frozenset()
    occurrences: list[Occurrence] = field(default_factory=list)
    edges: dict[Edge, tuple[Evidence, ...]] = field(default_factory=dict)
    diagnostics: list[Diagnostic] = field(default_factory=list)
    #: Words that are references without a target.
    unresolved: set[str] = field(default_factory=set)
    #: Occupied numbers of each family, including unresolved references (REQ-009).
    slots: dict[object, set[int]] = field(default_factory=dict)
    #: Width of the widest completed member of each family (REQ-010).
    widths: dict[object, int] = field(default_factory=dict)
    source_provenance: list[dict] = field(default_factory=list)

    @property
    def unsafe(self) -> list[Diagnostic]:
        """Findings that forbid allocation and publication."""
        return [item for item in self.diagnostics if item.code in UNSAFE]
