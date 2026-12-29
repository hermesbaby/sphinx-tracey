"""TST-45/46/48: actual TIF writer, independent reader and byte witnesses."""

import hashlib
import json
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from sphinx_tracey.tif import (
    TIFError,
    load,
    semantic_projection,
    validate,
    verify_source_bytes,
)


def data(result):
    return json.loads((result.out / "index.tracey.json").read_text(encoding="utf-8"))


def test_canonical_index_name_and_item_wire_vocabulary(site):
    """TST-45 (REQ-057): fixed index filename and canonical item fields."""
    site.conf('project = "Different Project"')
    result = site.model("# Root ^REQ-001\n")
    path = result.out / "index.tracey.json"
    assert path.is_file()
    assert not (result.out / "project.tracey.json").exists()
    index = load(path)
    assert index["items"][0]["identity"]["id"] == "REQ-001"
    assert "artifacts" not in index
    assert index["destinations"][0]["item"]["id"] == "REQ-001"


def test_reference_content_and_projection(site):
    """TST-45 (REQ-057): both profiles, ordered source bytes and document selection."""
    site.index("# Root ^REQ-001\n\nCafé.\n\n```{include} part.inc\n```\n\nEnd.\n")
    site.put("part.inc", b"Included\r\n")
    site.put("test.md", "# Test ^TST-001\n\nVerifies REQ-001.\n")
    site.conf('exclude_patterns = ["part.inc"]\n')
    reference = data(site.model())
    assert reference["contentProfile"] == "reference-only"
    schema = Path(__file__).parents[2] / "src/sphinx_tracey/schemas/tif-1.schema.json"
    Draft202012Validator(json.loads(schema.read_text())).validate(reference)
    validate(reference)
    site.conf('tracey_tif_content = True\nexclude_patterns = ["part.inc"]\n')
    content = data(site.model())
    assert semantic_projection(content) == semantic_projection(reference)
    sources = {s["id"]: s for s in content["sources"]}
    scope = next(
        a["scope"] for a in content["items"] if a["identity"]["id"] == "REQ-001"
    )
    assert scope["status"] == "exact"
    digest = hashlib.sha256(b"tracey-scope-v1\0")
    for fragment in scope["fragments"]:
        location = fragment["location"]
        region = location["region"]
        raw = site.read(sources[location["source"]]["uri"])
        start, length = region["byteOffset"], region["byteLength"]
        piece = raw[start : start + length]
        assert fragment["text"].encode("utf-8") == piece
        digest.update(length.to_bytes(8, "big") + piece)
    assert scope["contentSha256"] == digest.hexdigest()
    assert scope["fragments"][1]["location"]["placements"]
    validate(content)
    assert set(verify_source_bytes(content, site.src).values()) == {"verified"}
    site.conf('tracey_tif_documents = "test"\nexclude_patterns = ["part.inc"]\n')
    filtered = data(site.model())
    assert filtered["selection"] == {
        "kind": "documents",
        "complete": False,
        "documents": ["test"],
        "externalProjects": [],
    }
    assert {a["identity"]["id"] for a in filtered["items"]} == {
        "TST-001",
        "REQ-001",
    }
    assert all(o["document"] == "test" for o in filtered["occurrences"])
    validate(filtered)


def test_authored_subject_not_structural_owner(site):
    """TST-48 (REQ-060): preserve and independently check the explicit subject."""
    result = site.model(
        "# Definitions\n\n^REQ-001 Requirement.\n\n^TST-001 Test.\n\n# Table ^DOC-001\n\n| ID | Verifies |\n| --- | --- |\n| TST-001 | REQ-001 |\n"
    )
    model = data(result)
    edge = next(e for e in model["relationships"] if e["type"] == "verifies")
    evidence = edge["evidence"][0]
    occurrence = next(
        o for o in model["occurrences"] if o["id"] == evidence["occurrence"]
    )
    assert occurrence["owner"]["id"] == "DOC-001"
    assert evidence["subject"]["id"] == "TST-001"
    validate(model)
    evidence["subject"]["id"] = "DOC-001"
    with pytest.raises(TIFError):
        validate(model)


def test_raw_reader_rejects_duplicate_keys_and_invalid_edges(tmp_path):
    """TST-48 (REQ-060): raw duplicate keys and forged canonical orientation."""
    path = tmp_path / "input.tracey.json"
    path.write_text(
        '{"format":"tracey-interchange","format":"other"}', encoding="utf-8"
    )
    with pytest.raises(TIFError, match="duplicate"):
        load(path)
    example = Path(__file__).parents[1] / "fixtures/tif/content.tracey.json"
    # Independent positive fixture is checked without a Sphinx project.
    model = load(example)
    model["relationships"][0]["source"] = model["relationships"][0]["target"]
    with pytest.raises(TIFError):
        validate(model)


def test_build_metadata_and_semantic_equivalence(site, monkeypatch):
    """TST-46 (REQ-058): clean, incremental, parallel and credential-safe Git/CI facts."""

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(site.base), *args], text=True
        ).strip()

    git("init", "-q")
    git("config", "user.name", "Tracey Test")
    git("config", "user.email", "test@example.invalid")
    git("config", "core.autocrlf", "false")
    git(
        "remote",
        "add",
        "origin",
        "https://example-user:secret-token@example.invalid/p.git?token=secret-query",
    )
    site.index("# Root ^REQ-001\n\nText.\n")
    site.put(
        "test.md", "---\norphan: true\n---\n# Test ^TST-001\n\nVerifies REQ-001.\n"
    )
    git("add", "source")
    git("commit", "-qm", "source")
    monkeypatch.setenv("GITHUB_RUN_ID", "123")
    monkeypatch.setenv("GITHUB_REPOSITORY", "example/project")
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
    first = data(site.build("tracey", name="stable"))
    assert first["build"]["runId"] == "123"
    assert first["versionControlProvenance"][0]["revisionId"] == git(
        "rev-parse", "HEAD"
    )
    assert (
        first["versionControlProvenance"][0]["repositoryUri"]
        == "https://example.invalid/p.git"
    )
    assert "secret-token" not in json.dumps(first) and "secret-query" not in json.dumps(
        first
    )
    assert set(verify_source_bytes(first, site.base).values()) == {"verified"}
    monkeypatch.setenv("GITHUB_RUN_ID", "124")
    incremental = data(site.build("tracey", name="stable"))
    parallel = data(site.build("tracey", name="parallel", fresh=True, jobs=2))
    assert (
        semantic_projection(first)
        == semantic_projection(incremental)
        == semantic_projection(parallel)
    )
    assert incremental["build"]["runId"] == "124"
    site.index("# Root ^REQ-001\n\nChanged.\n")
    with pytest.raises(TIFError, match="identity mismatch"):
        verify_source_bytes(first, site.base)
    modified = data(site.build("tracey", name="stable"))
    assert any(s["state"] == "modified" for s in modified["sources"])


@pytest.mark.parametrize(
    "mutate",
    [
        lambda m: m["items"].append(deepcopy(m["items"][0])),
        lambda m: m["occurrences"].append(deepcopy(m["occurrences"][0])),
        lambda m: m["relationships"].append(deepcopy(m["relationships"][0])),
        lambda m: m["relationships"][0]["evidence"].append(
            deepcopy(m["relationships"][0]["evidence"][0])
        ),
        lambda m: m["destinations"].append(deepcopy(m["destinations"][0])),
        lambda m: m["items"][0]["marker"]["region"].update(endColumn=1),
        lambda m: m["items"][0]["marker"].update(source="unknown"),
        lambda m: m["occurrences"][0].update(declaringProject="unknown"),
        lambda m: m["items"][0].update(parent=m["items"][0]["identity"]),
        lambda m: m["items"][0]["scope"].update(contentSha256="0" * 64),
        lambda m: m["destinations"][0].update(
            uri="https://user:secret@example.invalid/"
        ),
        lambda m: m["diagnostics"].append(
            {"code": "tracey.invalid_configuration", "severity": "error"}
        ),
    ],
)
def test_adversarial_semantics(mutate):
    """TST-48 (REQ-060): independent structurally plausible but inconsistent records."""
    model = load(Path(__file__).parents[1] / "fixtures/tif/content.tracey.json")
    mutate(model)
    with pytest.raises(TIFError):
        validate(model)


def test_tif_generated_and_native_location(site):
    """TST-45 (REQ-057): generated and graphical sources are not fabricated ranges."""
    site.conf(
        'extensions += ["sphinxcontrib.datatemplates"]\ntracey_tif_content = True'
    )
    site.put("data.json", '{"id":"TC-001","target":"REQ-001"}')
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text id="a">REQ-001</text></svg>',
    )
    site.index(
        "# Title ^DOC-001\n\n^REQ-001 Requirement.\n\n```{datatemplate:json} data.json\n\n^{{ data.id }} Verifies {{ data.target }}.\n```\n\n```{figure} asset.svg\n^FIG-001 Caption.\n```\n"
    )
    model = data(site.build("tracey", strict=True))
    items = {a["identity"]["id"]: a for a in model["items"]}
    assert items["TC-001"]["marker"]["kind"] == "generated"
    assert items["TC-001"]["scope"]["status"] == "generated"
    assert items["DOC-001"]["scope"]["status"] == "partial"
    assert {
        o["location"]["kind"] for o in model["occurrences"] if o["target"] == "REQ-001"
    } == {"generated", "native"}
    validate(model)


def test_repeated_mentions_in_one_large_document(site):
    """TST-31: repeated candidates preserve multiplicity and exact witnesses."""
    content = (
        "# Root ^REQ-001\n\n"
        + "\n\n".join("See REQ-001 and `REQ-001`." for _ in range(200))
        + "\n"
    )
    export = data(site.model(content))
    references = [o for o in export["occurrences"] if o["target"] == "REQ-001"]
    assert len(references) == 200
    assert len({o["location"]["region"]["startLine"] for o in references}) == 200
    assert set(verify_source_bytes(export, site.src).values()) == {"verified"}
