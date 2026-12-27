"""Relationship-only tables are independent of artifact definitions."""

import pytest

DEFINITIONS = """
^TC-001 First test.

^TC-002 Second test.

^REQ-001 First requirement.

^REQ-002 Second requirement.

^REQ-003 Third requirement.
"""
TABLE = """
| ID     | Verifies         |
| ------ | ---------------- |
| TC-001 | REQ-001, REQ-002 |
| TC-002 | REQ-003          |
"""
EXPECTED = {
    ("TC-001", "verifies", "REQ-001"),
    ("TC-001", "verifies", "REQ-002"),
    ("TC-002", "verifies", "REQ-003"),
}


def test_relationship_only_forward_cross_document(site):
    """TST-41 (REQ-053): links, forward resolution and three precise edges."""
    site.index("# Relationships\n\n" + TABLE + "\n```{toctree}\nartifacts\n```\n")
    site.put("artifacts.md", "# Existing artifacts\n" + DEFINITIONS)
    html = site.build(strict=True)
    result = site.build("tracey", strict=True)
    assert html.statuscode == 0, html.warnings
    assert result.statuscode == 0, result.warnings
    assert result.edges == EXPECTED
    assert result.ids == dict.fromkeys(
        ("TC-001", "TC-002", "REQ-001", "REQ-002", "REQ-003"), "paragraph"
    )
    assert "artifacts.html#TC-001" in html.body()
    for edge in result.model["relationships"]:
        evidence = edge["evidence"][0]
        assert evidence["subject_location"]["path"] == "index.md"
        assert evidence["subject_location"]["line"] == evidence["location"]["line"]
        assert evidence["subject_location"]["column"] == 3
        assert evidence["header_location"] == {
            "path": "index.md",
            "line": 4,
            "column": 12,
        }
    assert all(o["owner"] is None for o in result.model["occurrences"])
    latex = site.build("latex", strict=True)
    assert latex.statuscode == 0, latex.warnings
    assert any("TC-001" in p.read_text() for p in latex.out.glob("*.tex"))
    assert (
        site.build("tracey", name="parallel", jobs=2, strict=True).model == result.model
    )
    site.put(
        "artifacts.md",
        "# Existing artifacts\n" + DEFINITIONS.replace("First test.", "Edited test."),
    )
    site.equals_clean(site.build(strict=True))
    site.equals_clean(site.build("tracey", strict=True), "tracey")


def test_relationship_only_mixed(site):
    """TST-41 (REQ-053): inverse, mixed headers, explicit rows and generic ownership."""
    result = site.model(
        "# Title\n"
        + DEFINITIONS
        + """
## Relationships ^DOC-001

| Artifact | Verifies | Est vérifié par | Notes |
| --- | --- | --- | --- |
| TC-001 | REQ-001 and REQ-002 | | REQ-003 |
| REQ-001 | | TC-001 | |
| ^TC-003 | REQ-003 | | |
| ordinary | REQ-003 | | |
""",
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    typed = {edge for edge in result.edges if edge[1] != "references"}
    assert typed == {
        ("TC-001", "verifies", "REQ-001"),
        ("TC-001", "verifies", "REQ-002"),
        ("TC-003", "verifies", "REQ-003"),
        ("DOC-001", "verifies", "REQ-003"),
    }
    assert ("DOC-001", "references", "TC-001") in result.edges
    assert ("DOC-001", "references", "REQ-003") in result.edges
    evidence = next(
        e["evidence"]
        for e in result.model["relationships"]
        if (e["source"], e["type"], e["target"]) == ("TC-001", "verifies", "REQ-001")
    )
    assert {e["direction"] for e in evidence} == {"forward", "inverse"}


@pytest.mark.parametrize(
    "subject,cell",
    [
        ("TC-999", "REQ-001"),
        ("UNKNOWN-999", "REQ-001"),
        ("TC-001, TC-002", "REQ-001"),
        ("TC-001", "TC-002 verifies REQ-001"),
    ],
)
def test_relationship_only_invalid_subject(site, subject, cell):
    """TST-41 (REQ-053): fail closed rather than attaching to an enclosing owner."""
    result = site.model(
        DEFINITIONS
        + f"""
## Relationships ^DOC-001

| ID | Verifies |
| --- | --- |
| {subject} | {cell} |
""",
        strict=True,
    )
    assert result.statuscode != 0
    assert not {edge for edge in result.edges if edge[1] == "verifies"}
    assert any(
        "relationship" in code or "undefined_reference" in code for code in result.codes
    )


@pytest.mark.parametrize("fmt", ["table", "list", "csv", "external", "rst"])
def test_relationship_only_native_formats(site, fmt):
    """TST-41 (REQ-053, REQ-043): same semantics through native adapters."""
    if fmt == "table":
        table = "```{table} Relationship table\n\n" + TABLE.strip() + "\n```"
    elif fmt == "list":
        table = """```{list-table}
:header-rows: 1

* - ID
  - Verifies
* - TC-001
  - REQ-001, REQ-002
* - TC-002
  - REQ-003
```"""
    elif fmt in {"csv", "external"}:
        content = 'ID,Verifies\nTC-001,"REQ-001, REQ-002"\nTC-002,REQ-003\n'
        if fmt == "external":
            site.put("relations.csv", content)
            table = "```{csv-table}\n:header-rows: 1\n:file: relations.csv\n```"
        else:
            table = "```{csv-table}\n:header-rows: 1\n\n" + content + "```"
    else:
        table = """```{eval-rst}
+--------+------------------+
| ID     | Verifies         |
+========+==================+
| TC-001 | REQ-001, REQ-002 |
+--------+------------------+
| TC-002 | REQ-003          |
+--------+------------------+
```"""
    result = site.model("# Table\n\n" + table + "\n\n" + DEFINITIONS, strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == EXPECTED
    if fmt == "external":
        for edge in result.model["relationships"]:
            assert edge["evidence"][0]["subject_location"]["path"] == "relations.csv"


def test_relationship_only_singleton_neutral_and_ordinary_columns(site):
    """TST-41 (REQ-053): known singleton subject and configured neutral predicate."""
    site.conf("""
        tracey_relationships = {"verifies": {"neutral": ["Verification"],
                                  "families": [["TC", "REQ"]]}}
    """)
    # A singleton subject is also resolvable; use an ordinary header for it.
    result = site.model(
        "# Table\n\n"
        + DEFINITIONS
        + "\n^CHECK An unnumbered artifact.\n\n"
        + """| Item | Verification | Validates | Notes |
| --- | --- | --- | --- |
| TC-001 | REQ-001 | REQ-002 | REQ-003 |
| CHECK | | REQ-002 | |
""",
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("TC-001", "verifies", "REQ-001"),
        ("TC-001", "validates", "REQ-002"),
        ("CHECK", "validates", "REQ-002"),
    }


def test_relationship_only_unknown_target_and_columns(site):
    """TST-41 (REQ-053): invalid targets and unrecognized headers are not claims."""
    result = site.model(
        "# Table\n"
        + DEFINITIONS
        + """
| Item | Verifies | Unknown heading |
| --- | --- | --- |
| TC-001 | UNKNOWN-123 | REQ-001 |
| TC-002 | | REQ-002 |
""",
        strict=True,
    )
    assert result.statuscode != 0
    assert result.edges == set()
    assert any("invalid_relationship_cell" in c for c in result.codes)


@pytest.mark.pdf
def test_relationship_only_pdf_links(site):
    """TST-41 (REQ-053): both subject and target link to their existing PDF destinations."""
    import os
    import re
    import shutil

    from pypdf import PdfReader
    from test_rendering import compile_pdf

    if not all(shutil.which(exe) for exe in ("latexmk", "pdflatex")):
        if os.environ.get("TRACEY_REQUIRE_PDF"):
            pytest.fail("TinyTeX required")
        pytest.skip("needs latexmk and pdflatex")

    site.index("# Relationships\n\n" + TABLE + "\n```{toctree}\nartifacts\n```\n")
    site.put("artifacts.md", "# Existing artifacts\n" + DEFINITIONS)
    result = site.build("latex", strict=True)
    assert result.statuscode == 0, result.warnings
    reader = PdfReader(compile_pdf(result.out, "fixture"))
    aux = (result.out / "fixture.aux").read_text(encoding="utf-8")
    used = {
        a.get_object()["/A"].get("/D")
        for page in reader.pages
        for a in page.get("/Annots") or []
        if "/A" in a.get_object()
    }
    for identifier in ("TC-001", "TC-002", "REQ-001", "REQ-002", "REQ-003"):
        match = re.search(
            rf"\\newlabel\{{artifacts:{identifier}\}}\{{\{{.*?\}}\{{\d+\}}\{{.*?\}}\{{([^{{}}]+)\}}\{{\}}\}}",
            aux,
        )
        assert match and match[1] in reader.named_destinations
        assert match[1] in used
