"""The VS Code extension ports the grammar of Tracey (ADR-027).

These tests derive the expectations of the extension from Tracey. The tests of
the extension, ``npm test`` in ``editors/vscode``, compare its results with them.
After an intended change, update the files and then adapt the extension::

    TRACEY_UPDATE_VSCODE=1 uv run pytest tests/integration/test_vscode_extension.py
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from sphinx_tracey.relationship_vocabulary import BUILTIN
from sphinx_tracey.relationships import Vocabulary
from sphinx_tracey.syntax import parse_identifier, scan_references

TESTS = Path(__file__).resolve().parents[1]
EXTENSION = TESTS.parent / "editors/vscode"
UPDATE = os.environ.get("TRACEY_UPDATE_VSCODE") == "1"

pytestmark = pytest.mark.skipif(not EXTENSION.is_dir(), reason="no extension")


def check(path: Path, expected: object) -> None:
    if UPDATE:
        text = json.dumps(expected, ensure_ascii=False, indent=1)
        path.write_text(text + "\n", encoding="utf-8", newline="\n")
    assert json.loads(path.read_text(encoding="utf-8")) == expected


def test_vocabulary():
    """TST-57 (REQ-072): the extension contains the current built-in vocabulary."""
    expected = {
        key: {direction: list(phrases) for direction, phrases in spec.items()}
        for key, spec in BUILTIN.items()
    }
    check(EXTENSION / "data/vocabulary.json", expected)


def parametrized(name: str) -> Iterator[str]:
    """Yield the texts that the grammar tests of Tracey use."""
    spec = importlib.util.spec_from_file_location("grammar_samples", TESTS / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for function in vars(module).values():
        for mark in getattr(function, "pytestmark", ()):
            if mark.name == "parametrize":
                for case in mark.args[1]:
                    first = case[0] if isinstance(case, tuple) else case
                    if isinstance(first, str):
                        yield first


def interpretation(vocabulary: Vocabulary, text: str) -> dict[str, object]:
    def claim(declaration):
        return [
            declaration.subject[1] if declaration.subject else None,
            *(declaration.predicate[:2] if declaration.predicate else (None, None)),
            [target for _, target in declaration.targets],
        ]

    declaration, identifier = vocabulary.parse(text), parse_identifier(text)
    return {
        "text": text,
        "references": [word for _, word in scan_references(text)],
        "declaration": claim(declaration) if declaration else None,
        "prose": [claim(found) for _, found in vocabulary.prose(text)],
        "identifier": identifier
        and [
            str(identifier.family),
            None if identifier.number is None else str(identifier.number),
            identifier.width,
        ],
    }


def test_grammar():
    """TST-57 (REQ-072): both implementations interpret the same samples equally."""
    samples = {
        f"{phrase}{colon} B-2"
        for spec in BUILTIN.values()
        for phrases in spec.values()
        for phrase in phrases
        for colon in ("", ":")
    }
    for name in (
        "unit/test_syntax.py",
        "unit/test_relationships.py",
        "integration/test_prose.py",
    ):
        samples |= set(parametrized(name))
    assert len(samples) > 300
    vocabulary = Vocabulary.create()
    expected = [interpretation(vocabulary, text) for text in sorted(samples)]
    check(EXTENSION / "test/grammar.expected.json", expected)


def test_index(tmp_path):
    """TST-57 (REQ-071, REQ-072): the same index in every supported source format."""
    source = EXTENSION / "test/fixture/docs"
    command = [sys.executable, "-m", "sphinx", "-q", "-E", "-b", "tracey"]
    subprocess.run(
        [*command, "-d", tmp_path / "cache", source, tmp_path / "out"], check=True
    )
    index = json.loads((tmp_path / "out/index.tracey.json").read_text(encoding="utf-8"))
    # Only what the extension derives as well; revisions and hashes always change.
    names = {s["id"]: s["uri"].split("fixture/docs/")[-1] for s in index["sources"]}
    items = []
    for item in index["items"]:
        marker = item["marker"]
        region = marker["region"]
        place = [names[marker["source"]], region["startLine"], region["startColumn"]]
        items.append({"id": item["identity"]["id"], "place": place})
    relationships = [
        [r["source"]["id"], r["type"], r["target"]["id"]]
        for r in index["relationships"]
        if r["type"] != "references"
    ]
    occurrences = [[o["target"], o["status"]] for o in index["occurrences"]]
    expected = {
        "items": sorted(items, key=lambda i: i["id"]),
        "occurrences": sorted(occurrences),
        "relationships": sorted(relationships),
    }
    check(EXTENSION / "test/fixture.expected.json", expected)
