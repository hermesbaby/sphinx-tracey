"""Resolution of the complete corpus."""

from __future__ import annotations

import random

import pytest

from sphinx_tracey.diagnostics import Location
from sphinx_tracey.model import (
    Block,
    Definition,
    DocumentData,
    External,
    Mention,
    Span,
    Statement,
)
from sphinx_tracey.registry import Constraint, build_model
from sphinx_tracey.relationships import ConfigurationError, Vocabulary


class Corpus:
    """Build the facts of documents without parsing."""

    def __init__(self):
        self.documents = {}
        self.line = {}

    def next(self, doc):
        self.documents.setdefault(doc, DocumentData())
        self.line[doc] = self.line.get(doc, 0) + 1
        return self.line[doc]

    def define(self, text, *references, doc="a", parent=None):
        line, data = self.next(doc), self.documents[doc]
        index = len(data.definitions)
        data.definitions.append(
            Definition(
                text,
                doc,
                Location(f"{doc}.md", line, 1),
                Span(line * 100, line * 100 + 5),
                "paragraph",
                "leading",
                text.title(),
                line,
                parent,
            )
        )
        self.mention(*references, doc=doc, owner=index)
        return index

    def mention(self, *references, doc="a", owner=None):
        line, data = self.next(doc), self.documents[doc]
        block = len(data.blocks)
        data.blocks.append(Block(f"{doc}.md", owner))
        for number, word in enumerate(references):
            data.words[word] = (*data.words.get(word, ()), block, line, number + 1)
        return block, line

    def declare(self, text, doc="a", owner=None, header=None, vocabulary=None):
        vocabulary = vocabulary or Vocabulary.create()
        parsed = vocabulary.parse(text)
        names = [w for _, w in filter(None, [parsed.subject, *parsed.targets])]
        block, line = self.mention(*names, doc=doc, owner=owner)
        mentions = [Mention(w, block, line, n + 1) for n, w in enumerate(names)]
        subject = mentions.pop(0) if parsed.subject else None
        self.documents[doc].statements.append(
            Statement(
                block,
                line,
                1,
                header and vocabulary.find(header),
                parsed.predicate,
                subject,
                tuple(mentions),
                None,
                False,
            )
        )

    def build(self, **options):
        return build_model(self.documents, **options)


@pytest.fixture
def corpus():
    return Corpus()


def codes(model):
    return [d.code for d in model.diagnostics]


def test_uniqueness(corpus):
    """TST-08 (REQ-005, REQ-009): exact identities and numeric slots."""
    for text in ("REQ-001", "TC-001", "REQ_001", "req-001"):
        corpus.define(text)
    corpus.define("TC-001", doc="b")
    model = corpus.build()
    assert codes(model) == ["duplicate_number", "similar_family", "duplicate_id"]
    assert set(model.items) == {"REQ-001", "REQ_001", "req-001"}
    assert model.ambiguous == {"TC-001"}


def test_moved_identity_still_resolves(corpus):
    """TST-08 (REQ-005, REQ-014)."""
    corpus.define("TC-001", "REQ-001", doc="b")
    corpus.define("REQ-001", doc="c")
    moved = Corpus()
    moved.define("TC-001", "REQ-001", doc="b")
    moved.define("REQ-001", doc="z")
    assert corpus.build().edges.keys() == moved.build().edges.keys()


def test_reference_classification(corpus):
    """TST-10 (REQ-007, REQ-009, REQ-014, REQ-020): forward, unresolved, unknown."""
    corpus.define(
        "TC-001", "REQ-002", "REQ-009", "REQ_002", "UTF-8", "RQE-002", "word", "LOGIN"
    )
    corpus.define("REQ-002", doc="z")
    corpus.define("LOGIN", doc="z")
    model = corpus.build()
    assert {o.target: o.status for o in model.occurrences} == {
        "REQ-002": "resolved",
        "REQ-009": "undefined",
        "REQ_002": "undefined",
        "LOGIN": "resolved",
    }
    messages = {
        d.code: d.message for d in model.diagnostics if "REQ_002" not in d.message
    }
    assert messages == {
        "undefined_reference": "REQ-009 is not defined; did you mean REQ-002?",
        "potential_typo": "RQE-002 is not a reference; did you mean REQ-002?",
    }
    family = model.items["REQ-002"].identifier.family
    assert model.slots[family] == {2, 9}
    assert "REQ_002 is not defined; did you mean REQ-002?" in [
        d.message for d in model.diagnostics
    ]


def test_pending_requests_are_no_targets(corpus):
    """TST-13 (REQ-008, REQ-012)."""
    corpus.define("REQ-000", "REQ-000", "REQ-005")
    model = corpus.build()
    assert sorted(codes(model)) == ["pending_allocation", *["undefined_reference"] * 2]
    assert not model.items and len(model.pending) == 1
    assert next(iter(model.slots.values())) == {5}


def test_ownership(corpus):
    """TST-14 (REQ-014, REQ-015): innermost owner, no inheritance, no hierarchy edges."""
    parent = corpus.define("SYS-1", "X-1")
    corpus.define("SYS-2", "X-2", parent=parent)
    corpus.define("X-1")
    corpus.define("X-2")
    corpus.mention("X-1")
    model = corpus.build()
    assert set(model.edges) == {
        ("SYS-1", "references", "X-1"),
        ("SYS-2", "references", "X-2"),
    }
    assert model.items["SYS-2"].parent == "SYS-1"
    assert [o.owner for o in model.occurrences] == ["SYS-1", "SYS-2", None]


def test_typed_edges(corpus):
    """TST-14, TST-15 (REQ-016, REQ-017): canonical direction, all evidence retained."""
    owner = corpus.define("TC-001")
    corpus.define("REQ-001")
    corpus.define("REQ-002")
    corpus.declare("Verifies REQ-001 and REQ-002", owner=owner)
    corpus.declare("REQ-001 is verified by TC-001")
    corpus.declare("REQ-002 depends on REQ-001", owner=owner)
    model = corpus.build()
    assert set(model.edges) == {
        ("TC-001", "verifies", "REQ-001"),
        ("TC-001", "verifies", "REQ-002"),
        ("REQ-002", "depends-on", "REQ-001"),
    }
    evidence = model.edges["TC-001", "verifies", "REQ-001"]
    assert [(e.phrase, e.direction) for e in evidence] == [
        ("verifies", "forward"),
        ("is verified by", "inverse"),
    ]
    assert codes(model) == []


def test_incomplete_declarations(corpus):
    """TST-16 (REQ-014, REQ-016, REQ-017)."""
    owner = corpus.define("TC-001")
    corpus.define("REQ-001")
    corpus.declare("Verifies REQ-009 and REQ-001", owner=owner)
    corpus.declare("Verifies REQ-001")
    corpus.declare("See chapter")
    model = corpus.build()
    assert set(model.edges) == {("TC-001", "verifies", "REQ-001")}
    assert codes(model) == ["undefined_reference", "missing_subject"]


def test_neutral_predicates(corpus):
    """TST-15 (REQ-016): only a unique allowed orientation is accepted."""
    spec = {
        "checks": {"neutral": ["check"], "families": [("TC", "REQ")]},
        "links": {"neutral": ["link"]},
    }
    vocabulary = Vocabulary.create(spec)
    tc, req = corpus.define("TC-001"), corpus.define("REQ-001")
    corpus.declare("check REQ-001", owner=tc, vocabulary=vocabulary)
    corpus.declare("check TC-001", owner=req, vocabulary=vocabulary)
    corpus.declare("link TC-001", owner=req, vocabulary=vocabulary)
    model = corpus.build(vocabulary=vocabulary)
    assert set(model.edges) == {
        ("TC-001", "checks", "REQ-001"),
        ("REQ-001", "references", "TC-001"),
    }
    assert codes(model) == ["ambiguous_predicate"]


def test_configured_families(corpus):
    """TST-15 (REQ-016)."""
    vocabulary = Vocabulary.create({"verifies": {"families": [("TC", "REQ")]}})
    req = corpus.define("REQ-001")
    corpus.define("TC-001")
    corpus.declare("verifies TC-001", owner=req)
    model = corpus.build(vocabulary=vocabulary)
    # The text remains an ordinary mention, but makes no typed claim.
    assert set(model.edges) == {("REQ-001", "references", "TC-001")}
    assert codes(model) == ["relationship_conflict"]


def test_allowed_graphs(corpus):
    """TST-21 (REQ-009, REQ-027, REQ-028, REQ-041): retirement, loops and singletons."""
    corpus.define("REQ-001", "REQ-001", "REQ-002")
    corpus.define("REQ-002", "REQ-001")
    corpus.define("RETIRED")
    corpus.define("REQ-007", doc="retired")
    model = corpus.build()
    assert codes(model) == []
    assert ("REQ-001", "references", "REQ-001") in model.edges
    assert max(model.slots[model.items["REQ-001"].identifier.family]) == 7


def test_constraints(corpus):
    """TST-20 (REQ-027): explicit limits of direct relationships only."""
    owner = corpus.define("TC-001")
    corpus.define("REQ-001")
    corpus.define("REQ-002", "REQ-001")
    corpus.declare("Verifies REQ-001", owner=owner)
    constraints = [
        Constraint.create({"family": "REQ", "type": "verifies"}),
        Constraint.create(
            {
                "family": "TC",
                "type": "verifies",
                "direction": "outgoing",
                "min": 0,
                "max": 0,
                "severity": "error",
            }
        ),
    ]
    model = corpus.build(constraints=constraints)
    assert [(d.message.split()[0], d.severity) for d in model.diagnostics] == [
        ("TC-001", "error"),
        ("REQ-002", "warning"),
    ]
    for spec in (
        {},
        [],
        {"family": "R", "x": 1},
        {"family": "-"},
        {"family": "R", "min": "1"},
        {"family": "R", "direction": "up"},
        {"family": "R", "severity": "fatal"},
    ):
        with pytest.raises(ConfigurationError):
            Constraint.create(spec)


def test_named_families_create_no_references(corpus):
    """TST-10 (REQ-007, REQ-020): unknown names remain prose, typos are advice."""
    corpus.define("STK:Author", "STK:Reviewer", "STK:Autor", "STK-Author")
    corpus.define("Real-Time", "Real-World")
    model = corpus.build()
    assert not model.occurrences and not model.unresolved
    assert [(d.code, d.message.split()[0]) for d in model.diagnostics] == [
        ("potential_typo", "STK:Autor"),
        ("potential_typo", "STK-Author"),
    ]


def test_similar_names_of_one_family(corpus):
    """TST-18 (REQ-020): a common family does not hide a near-duplicate."""
    for text in ("STK:Engineer", "STK:Author", "STK:Engineeer", "STK-Author"):
        corpus.define(text)
    model = corpus.build()
    similar = [d for d in model.diagnostics if d.code == "similar_definition"]
    assert sorted(d.message.split(";")[0] for d in similar) == [
        "STK:Author is similar to STK-Author",
        "STK:Engineer is similar to STK:Engineeer",
    ]


def test_similar_named_families(corpus):
    """TST-18 (REQ-020): a typing error in the common part of several names."""
    for text in ("STK:Author", "STK:Auditor", "SKT:Reader", "ACT:Agent"):
        corpus.define(text)
    model = corpus.build()
    assert [(d.code, d.location.line) for d in model.diagnostics] == [
        ("similar_family", 5)
    ]
    assert "family SKT:* is similar to family STK:*" in model.diagnostics[0].message


def test_constraints_of_named_families(corpus):
    """TST-59 (REQ-027, REQ-074): the selector addresses names, not numbers."""
    corpus.define("NEED-001")
    owner = corpus.define("STK:Author")
    corpus.define("STK:Engineer")
    corpus.define("STK-001")
    corpus.declare("Depends on NEED-001", owner=owner)
    spec = {"type": "depends-on", "direction": "outgoing"}
    for family, violation in (("STK:*", "STK:Engineer"), ("STK", "STK-001")):
        constraint = Constraint.create({"family": family, **spec})
        model = corpus.build(constraints=[constraint])
        assert [(d.code, d.message.split()[0]) for d in model.diagnostics] == [
            ("constraint_violation", violation)
        ]


def test_constraint_without_items(corpus):
    """TST-59 (REQ-075): a constraint that checks nothing is reported."""
    corpus.define("STK:Author")
    corpus.define("NEW-000")
    constraints = [
        Constraint.create({"family": family, "min": 0, "severity": "error"})
        for family in ("STK", "STK:*", "NEW", "EXT", "STK")
    ]
    model = corpus.build(constraints=constraints, external=[external("EXT-001")])
    empty = [d for d in model.diagnostics if d.code == "empty_constraint"]
    assert [d.message.split(";")[0] for d in empty] == [
        "the constraint of family EXT applies to no local item",
        "the constraint of family STK applies to no local item",
    ]
    assert {d.severity for d in empty} == {"warning"}


def external(text, project="other", uri="https://x.org/#a"):
    return External(text, project, "main", "section", "Title", uri)


def test_external_items(corpus):
    """TST-23 (REQ-005, REQ-009, REQ-031, REQ-035): one global identity space."""
    corpus.define("REQ-001", "EXT-001", "EXT-002", "EXT-003", "DUP-001")
    corpus.define("LOC-001")
    model = corpus.build(
        external=[
            external("EXT-001"),
            external("EXT-002", uri=None),
            external("LOC-001"),
            external("REQ_001"),
            external("DUP-001"),
            external("DUP-001", "third"),
        ]
    )
    assert sorted(codes(model)) == [
        "duplicate_number",
        "inventory_conflict",
        "inventory_conflict",
        "missing_destination",
        "undefined_reference",
    ]
    assert set(model.edges) == {
        ("REQ-001", "references", "EXT-001"),
        ("REQ-001", "references", "EXT-002"),
    }
    assert model.ambiguous == {"LOC-001", "DUP-001"}


def test_large_project(corpus):
    """TST-31 (REQ-037, REQ-042): the effort grows linearly with the corpus."""
    import time

    for number in range(1, 10001):
        corpus.define(
            f"REQ-{number:05d}",
            f"REQ-{number % 10000 + 1:05d}",
            f"UTF-{number}",
            doc=f"d{number // 20}",
        )
    start = time.perf_counter()
    model = corpus.build()
    assert len(model.edges) == 10000 and codes(model) == []
    assert time.perf_counter() - start < 30


def test_order_of_documents_is_irrelevant(corpus):
    """TST-28, TST-31 (REQ-007, REQ-037): shuffled discovery yields the same model."""
    for number in range(1, 40):
        corpus.define(
            f"REQ-{number:03d}", f"REQ-{number + 1:03d}", "RQE-005", doc=f"d{number}"
        )
    expected = corpus.build()
    items = list(corpus.documents.items())
    for seed in range(3):
        random.Random(seed).shuffle(items)
        assert build_model(dict(items)) == expected


def test_repeated_diagnostics_reuse_complete_registry_queries(corpus, monkeypatch):
    """TST-31: repeated candidates reuse queries, not diagnostic evidence."""
    from collections import Counter

    from sphinx_tracey.registry import _Builder

    counts = Counter()
    for method in ("classify", "suggest", "typo"):
        original = getattr(_Builder, method)

        def counted(self, value, original=original, method=method):
            counts[method] += 1
            return original(self, value)

        monkeypatch.setattr(_Builder, method, counted)
    corpus.define("REQ-001")
    for number in range(10):
        corpus.mention("REQ-002", "RQE-001", doc=f"doc-{number}")
    model = corpus.build()
    assert counts == {"classify": 2, "suggest": 1, "typo": 1}
    assert codes(model).count("undefined_reference") == 10
    assert codes(model).count("potential_typo") == 10
