"""The VS Code extension ports the grammar; keep its data in step with Tracey.

The extension compares itself with these files in its own tests. After an
intended change, update them with ``TRACEY_UPDATE_VSCODE=1 uv run pytest <this file>``
and run ``npm test`` in ``editors/vscode``.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from sphinx_tracey.relationship_vocabulary import BUILTIN

EXTENSION = Path(__file__).parents[2] / "editors/vscode"
UPDATE = os.environ.get("TRACEY_UPDATE_VSCODE") == "1"


def check(path: Path, expected: object, indent: int) -> None:
    if UPDATE:
        text = json.dumps(expected, ensure_ascii=False, indent=indent)
        path.write_text(text + "\n", encoding="utf-8", newline="\n")
    assert json.loads(path.read_text(encoding="utf-8")) == expected


def test_vocabulary():
    expected = {
        key: {direction: list(phrases) for direction, phrases in spec.items()}
        for key, spec in BUILTIN.items()
    }
    check(EXTENSION / "data/vocabulary.json", expected, 1)


def test_fixture_index(tmp_path):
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
    check(EXTENSION / "test/fixture.expected.json", expected, 1)
