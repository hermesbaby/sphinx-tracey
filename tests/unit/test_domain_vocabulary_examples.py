"""TST-52: maintained optional vocabulary resources and their UML models."""

import re
from pathlib import Path

import pytest

from sphinx_tracey.relationships import Vocabulary, parse_family

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "examples" / "vocabularies"
FILES = sorted(EXAMPLES.glob("*.yaml"))


@pytest.mark.parametrize("builtin", [True, False])
def test_examples_compose_and_match_uml(builtin):
    """TST-52 (REQ-065): check each example against its canonical UML model."""
    assert len(FILES) == 8
    combined = Vocabulary.from_resources(
        {"builtin": builtin, "files": [p.name for p in FILES]}, EXAMPLES
    )
    path = (
        ROOT
        / "docs"
        / "02-user-documentation/03-engineering-practices/02-domain-vocabularies.md"
    )
    doc = path.read_text(encoding="utf-8")
    sections = re.findall(
        r"@startuml\n(.*?)@enduml.*?\{literalinclude\} \.\./\.\./\.\./examples/vocabularies/([^\n]+)",
        doc,
        re.S,
    )
    assert {name for _, name in sections} == {p.name for p in FILES}
    for diagram, name in sections:
        vocabulary = Vocabulary.from_resources(
            {"builtin": False, "files": [name]}, EXAMPLES
        )
        labels = dict(re.findall(r'class "([A-Z]+)\\n[^"\n]+" as (\w+)', diagram))
        alias_to_family = {
            alias: parse_family(family) for family, alias in labels.items()
        }
        actual = {
            (key, alias_to_family[source], alias_to_family[target])
            for source, target, key in re.findall(
                r"^(\w+) --> (\w+) : ([\w-]+)$", diagram, re.M
            )
        }
        expected = {
            (key, source, target)
            for key, pairs in vocabulary.pairs.items()
            for source, target in pairs
        }
        assert actual == expected
        for key, source, target in expected:
            assert combined.allows(key, source, target)
            assert not combined.allows(key, target, source)
        for predicate in vocabulary.phrases.values():
            assert combined.find(predicate.phrase) == predicate
    default = Vocabulary.from_resources({}, EXAMPLES)
    assert default == Vocabulary.create()
    assert not default.pairs
