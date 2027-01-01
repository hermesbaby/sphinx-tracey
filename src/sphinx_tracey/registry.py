"""Derive the project model from the facts of all documents.

The functions are pure and deterministic: the result depends neither on the
order of the documents nor on how they were read (REQ-037, DD-04, DD-13).
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from .diagnostics import ERROR, WARNING, Diagnostic, Location
from .model import (
    Definition,
    DocumentData,
    Edge,
    Evidence,
    External,
    Item,
    Mention,
    Model,
    Occurrence,
    Statement,
)
from .relationships import (
    FORWARD,
    GENERIC,
    ConfigurationError,
    Vocabulary,
    parse_family,
)
from .similarity import MAX_SUGGESTIONS, FamilyIndex, IdentifierIndex, closest
from .syntax import Family, Identifier, natural_key, parse_identifier


@dataclass(frozen=True)
class Constraint:
    """An explicit limit for the number of relationships (REQ-027)."""

    family: Family
    direction: str
    type: str
    minimum: int
    maximum: int | None
    severity: str

    @classmethod
    def create(cls, spec: Any) -> Constraint:
        if not isinstance(spec, Mapping):
            raise ConfigurationError(
                "tracey_constraints must be a list of dictionaries"
            )
        unknown = set(spec) - {"family", "direction", "type", "min", "max", "severity"}
        if unknown:
            raise ConfigurationError(
                f"unknown keys of a constraint: {', '.join(sorted(unknown))}"
            )
        if "family" not in spec:
            raise ConfigurationError("a constraint needs 'family'")
        direction = spec.get("direction", "incoming")
        severity = spec.get("severity", WARNING)
        minimum, maximum = spec.get("min", 1), spec.get("max")
        if direction not in ("incoming", "outgoing"):
            raise ConfigurationError(
                f"direction {direction!r} of a constraint is invalid"
            )
        if severity not in (WARNING, ERROR):
            raise ConfigurationError(
                f"severity {severity!r} of a constraint is invalid"
            )
        if not isinstance(minimum, int) or not isinstance(maximum, int | None):
            raise ConfigurationError("'min' and 'max' of a constraint must be numbers")
        return cls(
            parse_family(spec["family"]),
            direction,
            str(spec.get("type", GENERIC)),
            minimum,
            maximum,
            severity,
        )


@dataclass
class _Builder:
    documents: Mapping[str, DocumentData]
    external: Sequence[External]
    vocabulary: Vocabulary
    constraints: Sequence[Constraint]
    imported: Sequence[dict] = ()
    project: str = ""
    model: Model = field(default_factory=Model)
    #: Valid definitions as (docname, index) for the attribution of blocks.
    owners: dict[tuple[str, int], str] = field(default_factory=dict)

    def report(
        self,
        code: str,
        message: str,
        location: Location | None = None,
        related: Iterable[Location] = (),
        severity: str | None = None,
    ) -> None:
        self.model.diagnostics.append(
            Diagnostic(code, message, location, tuple(related), severity)
        )

    def build(self) -> Model:
        for name in sorted(self.documents):
            self.model.diagnostics.extend(self.documents[name].diagnostics)
        self.collect_definitions()
        self.check_numbers()
        self.families = {a.identifier.family for a in self.model.items.values()}
        self.families |= {
            parse_identifier(text).family for text in self.model.ambiguous
        }
        self.families |= {parse_identifier(d.id).family for d in self.model.pending}
        self.index = FamilyIndex(self.families)
        self.members: dict[Family, list[str]] = defaultdict(list)
        self._number_members: dict[Family, dict[int | None, list[str]]] = {}
        self._identifier_indexes: dict[Family, IdentifierIndex] = {}
        self._suggestions: Counter[Family] = Counter()
        for text in sorted(self.model.items, key=natural_key):
            self.members[self.model.items[text].identifier.family].append(text)
        self.check_similarity()
        self.resolve()
        self.import_edges()
        self.check_constraints()
        self.check_delimiters()
        self.model.occurrences.sort(key=lambda o: (o.location, o.target, o.docname))
        self.model.edges = dict(
            sorted(
                self.model.edges.items(),
                key=lambda item: tuple(map(natural_key, item[0])),
            )
        )
        self.model.diagnostics = sorted(
            dict.fromkeys(self.model.diagnostics), key=lambda d: d.sort_key
        )
        return self.model

    # Definitions (REQ-004, REQ-005, REQ-031, REQ-036)

    def collect_definitions(self) -> None:
        model = self.model
        instances: dict[object, list[tuple[str, int, Definition]]] = defaultdict(list)
        for name in sorted(self.documents):
            for index, item in enumerate(self.documents[name].definitions):
                key = (item.location, item.span, item.id)
                instances[key].append((name, index, item))
        by_id: dict[str, list[tuple[str, int, Definition]]] = defaultdict(list)
        ambiguous: set[str] = set()
        for key in sorted(instances, key=lambda k: (k[0], k[2])):
            group = instances[key]
            name, index, item = group[0]
            if len(group) > 1:
                documents = ", ".join(sorted({n for n, _, _ in group}))
                self.report(
                    "repeated_definition",
                    f"{item.id} is instantiated {len(group)} times by includes "
                    f"(documents: {documents}); define it in a document that is "
                    "included only once",
                    item.location,
                )
                if not parse_identifier(item.id).pending:
                    ambiguous.add(item.id)
            elif parse_identifier(item.id).pending:
                model.pending.append(item)
                self.report(
                    "pending_allocation",
                    f"{item.id} requests a number; run 'sphinx-tracey allocate'",
                    item.location,
                )
            else:
                by_id[item.id].append((name, index, item))
        external: dict[str, list[External]] = defaultdict(list)
        for entry in self.external:
            external[entry.id].append(entry)
        for text in sorted({*by_id, *external}, key=natural_key):
            local, remote = by_id.get(text, []), external.get(text, [])
            identifier = parse_identifier(text)
            if len(local) > 1:
                first = local[0][2].location
                for _, _, item in local[1:]:
                    self.report(
                        "duplicate_id",
                        f"{text} is already defined",
                        item.location,
                        [first],
                    )
            if remote and (local or len(remote) > 1):
                projects = ", ".join(
                    sorted(f"{e.project} ({e.branch})" for e in remote)
                )
                location = local[0][2].location if local else None
                self.report(
                    "inventory_conflict",
                    f"{text} is also defined in the inventory by {projects}"
                    if local
                    else f"{text} is defined by several projects: {projects}",
                    location,
                )
            if text in ambiguous or len(local) + len(remote) > 1:
                ambiguous.add(text)
            elif local:
                name, index, item = local[0]
                self.owners[name, index] = text
                model.items[text] = Item(identifier, item.kind, item.title, item)
            else:
                entry = remote[0]
                model.items[text] = Item(
                    identifier, entry.kind, entry.title, external=entry
                )
        model.ambiguous = frozenset(ambiguous)
        for (name, index), text in self.owners.items():
            parent = self.documents[name].definitions[index].parent
            while parent is not None and (name, parent) not in self.owners:
                parent = self.documents[name].definitions[parent].parent
            if parent is not None:
                model.items[text].parent = self.owners[name, parent]

    def check_numbers(self) -> None:
        """Reject two spellings of the same number in a family (REQ-009).

        Retired items that remain documented are ordinary definitions and
        keep their numbers (REQ-028).
        """
        model = self.model
        spellings: dict[tuple[Family, int], list[str]] = defaultdict(list)
        for text in sorted({*model.items, *model.ambiguous}, key=natural_key):
            identifier = parse_identifier(text)
            if identifier.number is not None:
                self.occupy(identifier)
                family = identifier.family
                model.widths[family] = max(
                    model.widths.get(family, 0), identifier.width
                )
                spellings[family, identifier.number].append(text)
        for (family, number), texts in spellings.items():
            for text in texts[1:]:
                self.report(
                    "duplicate_number",
                    f"{text} and {texts[0]} both occupy number {number} of "
                    f"family {family}",
                    self.location(text),
                    filter(None, [self.location(texts[0])]),
                )

    def check_delimiters(self) -> None:
        """Advise one spelling of the common part of a family (REQ-076).

        The segments of a family are equal, so different prefixes differ in
        their delimiters only. Other projects cannot be corrected here.
        """
        local = [a.definition for a in self.model.items.values() if a.definition]
        local += self.model.pending
        families: dict[Family, dict[str, list[Definition]]] = {}
        for item in sorted(local, key=lambda d: (d.location, d.id)):
            identifier = parse_identifier(item.id)
            spellings = families.setdefault(identifier.family, {})
            spellings.setdefault(identifier.prefix, []).append(item)
        for family, spellings in families.items():
            # The first of equally frequent spellings prevails.
            usual = max(spellings, key=lambda prefix: len(spellings[prefix]))
            for prefix, items in spellings.items():
                if prefix == usual:
                    continue
                first = items[0]
                subject = (
                    f"{first.id} of family {family} begins with {prefix!r}"
                    if len(items) == 1
                    else f"{len(items)} identifiers of family {family} begin with "
                    f"{prefix!r}, such as {first.id}"
                )
                self.report(
                    "mixed_delimiters",
                    f"{subject}; the prevailing spelling is {usual!r}",
                    first.location,
                    [spellings[usual][0].location],
                )

    def occupy(self, identifier: Identifier) -> None:
        self.model.slots.setdefault(identifier.family, set()).add(identifier.number)

    def location(self, text: str) -> Location | None:
        trace_item = self.model.items.get(text)
        if trace_item and trace_item.definition:
            return trace_item.definition.location
        return None

    # Similarity (REQ-020)

    def check_similarity(self) -> None:
        """Report every pair of similar families once, at the smaller local one."""
        local = {
            family: next(filter(None, map(self.location, texts)), None)
            for family, texts in self.members.items()
        }
        seen: set[tuple[Family, Family]] = set()
        for family in sorted(local):
            for other in self.index.similar(family):
                pair = (min(family, other), max(family, other))
                if other not in local or pair in seen:
                    continue
                seen.add(pair)
                known, suspect = pair
                if len(self.members[suspect]) > len(self.members[known]):
                    known, suspect = suspect, known
                if local[suspect] is None:
                    known, suspect = suspect, known
                if local[suspect] is None:
                    continue  # Both belong to other projects.
                code, what = (
                    ("similar_family", "family ")
                    if family.numbered
                    else ("similar_definition", "")
                )
                self.report(
                    code,
                    f"{what}{suspect} is similar to {what}{known}; check the spelling",
                    local[suspect],
                    filter(None, [local[known]]),
                )

    def number_members(self, family: Family, number: int | None) -> list[str]:
        if family not in self._number_members:
            numbers: dict[int | None, list[str]] = defaultdict(list)
            for text in self.members[family]:
                numbers[self.model.items[text].identifier.number].append(text)
            self._number_members[family] = numbers
        return self._number_members[family].get(number, [])

    def suggest(self, identifier: Identifier) -> list[str]:
        """Rank corrections of an unresolved reference to a known family."""
        members = self.members[identifier.family]
        family = identifier.family
        same = self.number_members(family, identifier.number)
        if len(same) >= MAX_SUGGESTIONS:
            return same[:MAX_SUGGESTIONS]
        self._suggestions[family] += 1
        if len(members) >= 1000 and self._suggestions[family] >= 3:
            if family not in self._identifier_indexes:
                self._identifier_indexes[family] = IdentifierIndex(members)
            corrections = self._identifier_indexes[family].closest(identifier.text)
        else:
            corrections = closest(identifier.text, members)
        near = [t for t in corrections if t not in same]
        return (same + near)[:MAX_SUGGESTIONS]

    def typo(self, identifier: Identifier) -> list[str]:
        """Suggest existing items for a word of an unknown family."""
        if not identifier.family.numbered and not any(
            c in identifier.text for c in "-_.:"
        ):
            return []  # an ordinary word
        found = []
        for family in self.index.similar(identifier.family):
            found += self.number_members(family, identifier.number)
        return found[:MAX_SUGGESTIONS]

    # References and relationships (REQ-007, REQ-014 to REQ-018)

    def resolve(self) -> None:
        # The complete item/family registry is fixed during resolution.
        # Reserve an undefined slot once, but preserve every authored finding.
        classify = lru_cache(maxsize=65536)(self.classify)
        suggest = lru_cache(maxsize=65536)(self.suggest)
        typo = lru_cache(maxsize=65536)(self.typo)
        for name in sorted(self.documents):
            document = self.documents[name]
            status: dict[str, str] = {}
            for word in document.words:
                known = classify(word)
                if known:
                    status[word] = known
                    if known != "resolved":
                        self.model.unresolved.add(word)
            typed: dict[Mention, str] = {}
            for statement in document.statements:
                self.evaluate(name, document, statement, status, typed)
            for word, state in status.items():
                for mention in document.mentions(word):
                    self.record(
                        name, document, mention, state, typed.get(mention), suggest
                    )
            self.report_typos(document, status, typo)

    def classify(self, word: str) -> str | None:
        """Decide whether a word is a reference, using the complete registry."""
        if word in self.model.items:
            return "resolved"
        if word in self.model.ambiguous:
            return "ambiguous"
        if not word[-1].isdecimal():
            return None
        identifier = parse_identifier(word)
        if identifier is None or identifier.family not in self.families:
            return None
        if not identifier.pending:
            self.occupy(identifier)
        return "undefined"

    def record(
        self,
        name: str,
        document: DocumentData,
        mention: Mention,
        state: str,
        relationship: str | None,
        suggest: Callable[[Identifier], list[str]],
    ) -> None:
        block = document.blocks[mention.block]
        location = Location(block.path, mention.line, mention.column)
        owner = self.owner(name, block.owner)
        self.model.occurrences.append(
            Occurrence(
                mention.word,
                name,
                location,
                owner,
                state,
                relationship,
                block.resource,
                block.generated,
                document.mention_ranges.get(mention),
            )
        )
        if state == "undefined":
            identifier = parse_identifier(mention.word)
            if identifier.pending:
                message = f"{mention.word} has no number yet and cannot be referenced"
            else:
                message = f"{mention.word} is not defined"
                suggestions = suggest(identifier)
                if suggestions:
                    message += f"; did you mean {' or '.join(suggestions)}?"
            if block.resource:
                message += f" in {block.resource.path} ({block.resource.locator})"
            self.report(
                "undefined_reference",
                message,
                block.resource.placement if block.resource else location,
            )
        elif state == "resolved":
            external = self.model.items[mention.word].external
            if external and not external.uri:  # Never invent a URL (REQ-035).
                self.report(
                    "missing_destination",
                    f"{mention.word} of project {external.project} has no published "
                    "destination",
                    block.resource.placement if block.resource else location,
                )
            if relationship is None and owner:
                self.edge(
                    Edge(owner, GENERIC, mention.word),
                    Evidence(
                        location,
                        "",
                        FORWARD,
                        block.resource,
                        block.generated,
                        physical_range=document.mention_ranges.get(mention),
                        docname=name,
                        subject=owner,
                    ),
                )

    def owner(self, name: str, index: int | None) -> str | None:
        return None if index is None else self.owners.get((name, index))

    def edge(self, edge: Edge, evidence: Evidence) -> None:
        known = self.model.edges.get(edge, ())
        if evidence not in known:
            self.model.edges[edge] = tuple(
                sorted(
                    (*known, evidence),
                    key=lambda e: (
                        e.declaring_project or "",
                        e.location or Location("", 0),
                        e.phrase,
                        e.remote_occurrence or "",
                    ),
                )
            )

    def import_edges(self) -> None:
        """Attach only edges whose qualified endpoints resolve in the effective registry."""
        for snapshot in self.imported:
            project = snapshot["project"]["id"]
            repo = next(
                r
                for r in snapshot["versionControlProvenance"]
                if r["id"] == snapshot["project"]["sourceRepository"]
            )
            occurrences = {o["id"]: o for o in snapshot["occurrences"]}
            for edge in snapshot["relationships"]:

                def matches(ref):
                    trace_item = self.model.items.get(ref["id"])
                    if trace_item is None:
                        return False
                    return (
                        trace_item.external.project == ref["project"]
                        if trace_item.external
                        else ref["project"] == self.project
                    )

                if not all(matches(edge[k]) for k in ("source", "target")):
                    continue
                for evidence in edge["evidence"]:
                    self.edge(
                        Edge(edge["source"]["id"], edge["type"], edge["target"]["id"]),
                        Evidence(
                            None,
                            "",
                            evidence["direction"],
                            docname=occurrences[evidence["occurrence"]]["document"],
                            declaring_project=project,
                            revision=repo["revisionId"],
                            remote_occurrence=evidence["occurrence"],
                        ),
                    )

    def report_typos(
        self,
        document: DocumentData,
        status: Mapping[str, str],
        typo: Callable[[Identifier], list[str]],
    ) -> None:
        for word in document.words:
            if word in status:
                continue
            identifier = parse_identifier(word)
            suggestions = typo(identifier) if identifier else []
            if suggestions:
                for mention in document.mentions(word):
                    block = document.blocks[mention.block]
                    self.report(
                        "potential_typo",
                        f"{word} is not a reference; did you mean "
                        f"{' or '.join(suggestions)}?",
                        block.resource.placement
                        if block.resource
                        else Location(block.path, mention.line, mention.column),
                    )

    def evaluate(
        self,
        name: str,
        document: DocumentData,
        statement: Statement,
        status: Mapping[str, str],
        typed: dict[Mention, str],
    ) -> None:
        """Turn a complete controlled declaration into canonical edges."""
        block = document.blocks[statement.block]
        location = Location(block.path, statement.line, statement.column)
        header, predicate = statement.header, statement.predicate
        row_subject = None
        subject_location = None
        if statement.row_subject is not None:
            candidate = statement.row_subject
            # A numbered identifier is an intentional candidate even when its
            # family is unknown. Unnumbered words require registry recognition:
            # ordinary labels such as "row" are not item identifiers.
            possible = [
                m
                for m in candidate.mentions
                if m.word in status
                or (
                    (identifier := parse_identifier(m.word)) is not None
                    and identifier.number is not None
                )
            ]
            if possible:
                first = possible[0]
                subject_location = Location(
                    document.blocks[first.block].path, first.line, first.column
                )
                if not candidate.exact or len(possible) != 1:
                    self.report(
                        "invalid_relationship_cell",
                        "the first cell must contain exactly one bare relationship subject",
                        subject_location,
                    )
                    return
                row_subject = first.word
                if status.get(row_subject) != "resolved":
                    self.report(
                        "invalid_relationship_cell",
                        f"relationship row subject {row_subject} does not resolve",
                        subject_location,
                    )
                    return
                if statement.subject and statement.subject.word != row_subject:
                    self.report(
                        "relationship_conflict",
                        f"explicit subject {statement.subject.word} contradicts row subject "
                        f"{row_subject}",
                        location,
                    )
                    return
        if statement.invalid is not None:
            mentioned = any(
                m.block == statement.block for w in status for m in document.mentions(w)
            )
            if statement.in_row or row_subject or mentioned:
                self.report(
                    "invalid_relationship_cell",
                    f"cell {statement.invalid!r} below {header.phrase!r} is neither "
                    "empty nor a list of identifiers; separate them with commas",
                    location,
                )
            return
        words = [*statement.targets, *filter(None, [statement.subject])]
        if not all(m.word in status for m in words):
            # Ordinary prose such as "See chapter 3." or "Depends on weather."
            if header and (
                statement.in_row or row_subject or any(m.word in status for m in words)
            ):
                unknown = ", ".join(m.word for m in words if m.word not in status)
                self.report(
                    "invalid_relationship_cell",
                    f"cell below {header.phrase!r} contains unknown identifiers: "
                    f"{unknown}",
                    location,
                )
            return
        if header and predicate:
            opposed = {header.direction, predicate.direction} == {"forward", "inverse"}
            if header.type != predicate.type or opposed:
                self.report(
                    "relationship_conflict",
                    f"{predicate.phrase!r} contradicts the column header "
                    f"{header.phrase!r}",
                    location,
                )
                return
            if predicate.direction == "neutral":
                predicate = header._replace(phrase=predicate.phrase)
        predicate = predicate or header
        if statement.subject:
            subject = statement.subject.word
            subject_location = Location(
                block.path, statement.subject.line, statement.subject.column
            )
        elif row_subject is not None:
            subject = row_subject
        elif block.owner is not None:
            subject = self.owner(name, block.owner)
            if subject is None:
                return  # The invalid or pending definition is reported already.
        else:
            self.report(
                "missing_subject",
                f"{predicate.phrase!r} has no subject; name it explicitly or place the "
                "declaration inside an item",
                location,
            )
            return
        if statement.subject:
            typed[statement.subject] = predicate.type
            if status[subject] != "resolved":
                return
        family = parse_identifier(subject).family
        for mention in statement.targets:
            if status[mention.word] != "resolved":
                continue
            target = parse_identifier(mention.word).family
            direction = self.vocabulary.orient(predicate, family, target)
            place = Location(block.path, mention.line, mention.column)
            if direction is None:
                self.report(
                    "ambiguous_predicate",
                    f"{predicate.phrase!r} between {subject} and {mention.word} has no "
                    "unique direction; use a directed phrase or configure 'families'",
                    place,
                )
                continue
            source, sink = (
                (subject, mention.word)
                if direction == FORWARD
                else (mention.word, subject)
            )
            if not self.vocabulary.allows(
                predicate.type,
                parse_identifier(source).family,
                parse_identifier(sink).family,
            ):
                self.report(
                    "relationship_conflict",
                    f"{source} {predicate.type} {sink} violates the configured "
                    "families",
                    place,
                )
                continue
            typed[mention] = predicate.type
            self.edge(
                Edge(source, predicate.type, sink),
                Evidence(
                    place,
                    predicate.phrase,
                    direction,
                    generated=document.blocks[statement.block].generated,
                    subject_location=subject_location,
                    header_location=statement.header_location if row_subject else None,
                    physical_range=document.mention_ranges.get(mention),
                    docname=name,
                    subject=subject,
                ),
            )

    # Constraints (REQ-027)

    def check_constraints(self) -> None:
        for constraint in self.constraints:
            counts: Counter[str] = Counter()
            for edge in self.model.edges:
                if edge.type == constraint.type:
                    counts[
                        edge.target
                        if constraint.direction == "incoming"
                        else edge.source
                    ] += 1
            for text in self.members.get(constraint.family, ()):
                location, count = self.location(text), counts[text]
                if location is None:
                    continue
                limits = (
                    [f"at least {constraint.minimum}"]
                    if count < constraint.minimum
                    else []
                )
                if constraint.maximum is not None and count > constraint.maximum:
                    limits.append(f"at most {constraint.maximum}")
                if limits:
                    self.report(
                        "constraint_violation",
                        f"{text} has {count} {constraint.direction} "
                        f"{constraint.type!r} relationships, expected {limits[0]}",
                        location,
                        severity=constraint.severity,
                    )


def build_model(
    documents: Mapping[str, DocumentData],
    vocabulary: Vocabulary | None = None,
    external: Sequence[External] = (),
    constraints: Sequence[Constraint] = (),
    imported: Sequence[dict] = (),
    project: str = "",
) -> Model:
    """Resolve the facts of all *documents* and the selected *external* items."""
    return _Builder(
        documents,
        external,
        vocabulary or Vocabulary.create(),
        constraints,
        imported,
        project,
    ).build()
