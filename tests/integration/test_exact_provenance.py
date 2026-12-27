"""Independent raw-byte witnesses for the provenance collector."""

import hashlib
import subprocess

import pytest


def witness(raw, region, text):
    start = region["byteOffset"]
    end = start + region["byteLength"]
    assert raw[start:end] == text.encode("utf-8")

    # Independent code-point coordinates: CRLF is one physical line break.
    def position(offset):
        prefix = (
            raw[:offset].decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        )
        return (prefix.count("\n") + 1, len(prefix.rsplit("\n", 1)[-1]) + 1)

    assert position(start) == (region["startLine"], region["startColumn"])
    assert position(end) == (region["endLine"], region["endColumn"])


def test_marker_occurrence_and_paragraph_source_bytes(site):
    """TST-43, TST-44 (REQ-055, REQ-056): physical coordinates and scope."""
    raw = (
        b"\xef\xbb\xbf# Title\r\n\r\n"
        + (
            "^REQ-001 Café 😀 e\u0301\ttext.\r\n\r\n"
            "^TST-001 verifies REQ-001.\r\nSecond line REQ-001.\r\n\r\n"
            "Unrelated paragraph.\r\n"
        ).encode()
    )
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    artifacts = {a["id"]: a for a in result.model["artifacts"]}
    for id_, expected in (
        ("REQ-001", "^REQ-001 Café 😀 e\u0301\ttext."),
        ("TST-001", "^TST-001 verifies REQ-001.\r\nSecond line REQ-001."),
    ):
        a = artifacts[id_]
        witness(raw, a["markerRange"]["region"], "^" + id_)
        assert a["scope"]["status"] == "exact"
        (fragment,) = a["scope"]["fragments"]
        witness(raw, fragment["region"], expected)
        assert fragment["sha256"] == hashlib.sha256(raw).hexdigest()
    mentions = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(mentions) == 2
    for o in mentions:
        witness(raw, o["sourceRange"]["region"], "REQ-001")
    (source,) = result.model["sourceProvenance"]
    assert source["state"] == "local"
    assert source["sha256"] == hashlib.sha256(raw).hexdigest()


@pytest.mark.parametrize(
    ("body", "scope"),
    [
        (
            "# ^SEC-001 Heading\n\nBody.\n\n## Nested\n\nChild.\n\n# Other\n\nOutside.",
            "# ^SEC-001 Heading\n\nBody.\n\n## Nested\n\nChild.",
        ),
        (
            "* ^SEC-001 First\n  continuation.\n  * Nested\n* Sibling",
            "* ^SEC-001 First\n  continuation.\n  * Nested",
        ),
        (
            "^SEC-001 Definition\n: Body.\n\nOther\n: Unrelated.",
            "^SEC-001 Definition\n: Body.",
        ),
        (
            "| Left | Right |\n| --- | --- |\n| ^SEC-001 Row | Value |\n| Other | unrelated |",
            "| ^SEC-001 Row | Value |",
        ),
        (
            "~~~text\nprotected content\n~~~\n\n^SEC-001\n\nOther.",
            "~~~text\nprotected content\n~~~",
        ),
    ],
)
def test_structural_scope_slices(site, body, scope):
    """TST-44 (REQ-056): native syntax and detached markers, no sibling capture."""
    if body.startswith("# "):
        raw = (body + "\n").encode()
    else:
        raw = ("# Title\n\n" + body + "\n").encode()
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "SEC-001")
    assert a["scope"]["status"] == "exact"
    (fragment,) = a["scope"]["fragments"]
    witness(raw, fragment["region"], scope)
    witness(raw, a["markerRange"]["region"], "^SEC-001")


def test_git_state_compares_exact_committed_bytes(site):
    """TST-43 (REQ-055): committed, modified and untracked source bytes."""

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(site.base), *args], text=True
        ).strip()

    git("init", "-q")
    git("config", "user.name", "Tracey Test")
    git("config", "user.email", "test@example.invalid")
    git("config", "core.autocrlf", "false")
    site.index("# Title\n\n^REQ-001 Requirement.\n")
    git("add", "source/index.md")
    git("commit", "-qm", "source")
    revision = git("rev-parse", "HEAD")
    first = site.build("tracey", strict=True)
    (source,) = first.model["sourceProvenance"]
    assert source["state"] == "committed"
    assert source["uri"] == "source/index.md"
    assert source["revisionId"] == revision
    site.index("# Title\n\n^REQ-001 Changed.\n")
    site.put("extra.md", "---\norphan: true\n---\n\n# Extra\n\n^REQ-002 Second.\n")
    second = site.build("tracey", strict=True)
    sources = {s["uri"]: s for s in second.model["sourceProvenance"]}
    assert sources["source/index.md"]["state"] == "modified"
    assert sources["source/extra.md"]["state"] == "untracked"
    site.equals_clean(second, builder="tracey", strict=True)


def test_external_csv_row_range(site):
    """TST-44: CSV row includes quotes, delimiters and original CRLF."""
    csv = b'ID,Description\r\n"^TC-001","first, quoted\r\nsecond"\r\n'
    site.put("table.csv", csv)
    site.index("# Title\n\n```{csv-table}\n:file: table.csv\n:header-rows: 1\n```\n")
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "TC-001")
    assert a["scope"]["status"] == "exact"
    (fragment,) = a["scope"]["fragments"]
    witness(csv, fragment["region"], '"^TC-001","first, quoted\r\nsecond"')
    witness(csv, a["markerRange"]["region"], "^TC-001")


def test_native_rst_paragraph(site):
    """TST-44: observed native rST paragraph retains the authored slice."""
    body = "^REQ-001 Native paragraph."
    raw = ("# Title\n\n```{eval-rst}\n" + body + "\n```\n").encode()
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "REQ-001")
    assert a["scope"]["status"] == "exact"
    witness(raw, a["scope"]["fragments"][0]["region"], body)


def test_include_scope_does_not_claim_outer_directive_as_included_text(site):
    """TST-44: origin of a native included paragraph must not be overwritten."""
    site.put("part.inc", "^REQ-001 Included paragraph.\n")
    site.index("# Title ^SEC-001\n\n```{include} part.inc\n```\n")
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "REQ-001")
    assert (
        a["scope"]["status"] != "exact"
        or a["scope"]["fragments"][0]["path"] == "part.inc"
    )
    section = next(a for a in result.model["artifacts"] if a["id"] == "SEC-001")
    assert section["scope"]["status"] == "partial"


def test_document_scope(site):
    """TST-44: a sole top-level heading defines the whole authored document."""
    raw = b"# Title ^DOC-001\n\nBody.\n\n## Nested\n\nChild.\n"
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "DOC-001")
    assert a["scope"]["status"] == "exact"
    witness(raw, a["scope"]["fragments"][0]["region"], raw.decode().rstrip())
