"""Independent controlled prose sentence acceptance (REQ-052)."""

import pytest

#: These documents use every kind of delimiter on purpose (REQ-076).
MIXED = 'suppress_warnings = ["tracey.mixed_delimiters"]\n'


@pytest.mark.parametrize(
    "body",
    [
        "This is the text. It may have some more sentences. Verified by TST-001.",
        "This is the text. It may have some more sentences.\n  Verified by TST-001.",
        "This is the text. It may have some more sentences. Verified\n  by TST-001.",
    ],
)
def test_definition_list_prose(site, body):
    """TST-40 (REQ-052, REQ-016): equivalent line, sentence and wrapped forms."""
    result = site.model(
        f"# Title\n\n^REQ-001 This is the summary\n: {body}\n\n^TST-001 Test.\n",
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.ids["REQ-001"] == "definition"
    assert result.edges == {("TST-001", "verifies", "REQ-001")}
    assert result.owners == [("TST-001", "REQ-001")]
    definition = next(a for a in result.model["items"] if a["id"] == "REQ-001")
    assert definition["title"] == "This is the summary"
    occurrence = result.model["occurrences"][0]
    source = site.read().decode().splitlines()
    line = occurrence["location"]["line"]
    column = occurrence["location"]["column"]
    assert source[line - 1][column - 1 :].startswith("TST-001")


def test_prose_multiple_directions_and_wrapped_targets(site):
    """TST-40 (REQ-052, REQ-017): each authored occurrence has one witness."""
    site.conf(MIXED)
    result = site.model(
        """\
        # Title

        ^TST-001 First test.

        ^REQ.001 Requirement.

        ^REQ:002 Another.

        ^REQ-003 Third.

        ^TST-002 Details. Verifies REQ.001 and
        REQ:002. REQ-003 is verified by TST-002. Mentions REQ.001. Verifies REQ.001.
        """,
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("TST-002", "verifies", "REQ.001"),
        ("TST-002", "verifies", "REQ:002"),
        ("TST-002", "verifies", "REQ-003"),
        ("TST-002", "references", "REQ.001"),
    }
    assert len(result.model["occurrences"]) == 6
    edges = result.model["relationships"]
    first = next(
        e
        for e in edges
        if e["source"] == "TST-002"
        and e["target"] == "REQ.001"
        and e["type"] == "verifies"
    )
    assert len(first["evidence"]) == 2
    inverse = next(e for e in edges if e["target"] == "REQ-003")
    assert inverse["evidence"][0]["direction"] == "inverse"
    assert all(o["owner"] == "TST-002" for o in result.model["occurrences"])


@pytest.mark.parametrize(
    "predicate",
    [
        "Verifies",
        "Vérifie",
        "Verifica",
        "Verifiziert",
        "Verifica",
    ],
)
def test_multilingual_prose(site, predicate):
    """TST-40 (REQ-052, REQ-019): controlled language aliases remain shared."""
    result = site.model(
        f"# T\n\n^REQ-1 Requirement.\n\n^TST-1 Other sentence. {predicate} REQ-1.\n",
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TST-1", "verifies", "REQ-1")}


@pytest.mark.parametrize(
    "body",
    [
        "Other sentence. If feasible, verifies REQ-1.",
        "Other sentence. Does not verify REQ-1.",
        "Other sentence. Verifies REQ-1 or REQ-2.",
        "Other sentence.\nVerifies REQ-1\nor REQ-2.",
        'The note reads "Unconfirmed.\nVerifies REQ-1.\nNot checked."',
        "Other sentence. Verifies REQ-1?",
        'The note reads "Unconfirmed. Verifies REQ-1. Not checked."',
        "The note reads “Unconfirmed. Verifies REQ-1. Not checked.”",
        "The note reads (Unconfirmed. Verifies REQ-1. Not checked.)",
        "If feasible (pending approval.) Verifies REQ-1.",
        "Example e.g. Verifies REQ-1.",
        "Example e.g.\nVerifies REQ-1.",
        "Other sentence. If feasible,\nVerifies REQ-1.",
        "Other sentence. Verifies REQ-1 with qualifications.",
        "Other sentence. `Verifies REQ-1.`",
    ],
)
def test_no_partial_prose_claim(site, body):
    """TST-40 (REQ-052): qualifiers, questions and quoted/protected material."""
    result = site.model(
        f"# T\n\n^REQ-1 Requirement.\n\n^REQ-2 Other.\n\n^TST-1 {body}\n", strict=True
    )
    assert result.statuscode == 0, result.warnings
    assert all(e[1] == "references" for e in result.edges)


@pytest.mark.parametrize(
    "body",
    [
        "## Speed test ^TST-1\n\nVerifies REQ-1.\nVerifies: REQ_2",
        "## Speed test ^TST-1\n\nVerifies: REQ-1, REQ_2",
        "## Speed test ^TST-1\n\nOther sentence. Verifies: REQ-1 and\nREQ_2. Other.",
        "## Speed test ^TST-1\n\nVerifies:\nREQ-1, REQ_2",
        "^TST-1 Speed test\n: Other sentence. Verifies: REQ-1, REQ_2.",
        "| ID | Notes |\n|---|---|\n| ^TST-1 | Verifies: REQ-1, REQ_2 |",
        "| ID | Verifies |\n|---|---|\n| ^TST-1 | Verifies: REQ-1, REQ_2 |",
    ],
)
def test_colon_declaration(site, body):
    """TST-40 (REQ-052, REQ-016, REQ-018): same edges with and without a colon."""
    site.conf(MIXED)
    result = site.model(
        f"# T\n\n^REQ-1 Requirement.\n\n^REQ_2 Other.\n\n{body}\n", strict=True
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("TST-1", "verifies", "REQ-1"),
        ("TST-1", "verifies", "REQ_2"),
    }
    assert result.owners == [("REQ-1", "TST-1"), ("REQ_2", "TST-1")]
    evidence = [e for r in result.model["relationships"] for e in r["evidence"]]
    assert len(evidence) == 2


@pytest.mark.parametrize(
    "body",
    [
        "Not applicable:\nVerifies: REQ-1",
        "Other sentence. If feasible, verifies: REQ-1.",
        "Other sentence. Verifies: REQ-1 or REQ-2.",
        "Other sentence. Verifies: REQ-1?",
        'The note reads "Verifies: REQ-1."',
        "Other sentence. `Verifies: REQ-1`",
    ],
)
def test_no_partial_colon_claim(site, body):
    """TST-40 (REQ-052): the colon does not weaken the negative controls."""
    result = site.model(
        f"# T\n\n^REQ-1 Requirement.\n\n^REQ-2 Other.\n\n^TST-1 {body}\n", strict=True
    )
    assert result.statuscode == 0, result.warnings
    assert all(e[1] == "references" for e in result.edges)


def test_column_header_has_no_colon(site):
    """TST-40 (REQ-016, REQ-018): the colon belongs to a declaration, not a header."""
    result = site.model(
        """\
        # T

        ^REQ-1 Requirement.

        | ID | Verifies: |
        |---|---|
        | ^TST-1 | REQ-1 |
        """,
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TST-1", "references", "REQ-1")}


def test_colon_declaration_endpoint_diagnostics(site):
    """TST-40 (REQ-052, REQ-017): a colon declaration is a checked claim."""
    result = site.model("""\
        # T

        ^REQ-1 Requirement.

        ^TST-1 Details. Verifies: REQ-2.

        Verifies: REQ-1
        """)
    assert result.edges == set()
    assert {c.split(":")[-1] for c in result.codes} == {
        "undefined_reference",
        "missing_subject",
    }


def test_decimal_and_abbreviation_before_real_sentence(site):
    """TST-40 (REQ-052): internal punctuation does not invent boundaries."""
    result = site.model(
        "# T\n\n^REQ-1 Requirement.\n\n^TST-1 Check e.g. 1.25 units. Verifies REQ-1.\n",
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TST-1", "verifies", "REQ-1")}


def test_prose_in_untyped_table_cell_and_typed_header(site):
    """TST-40 (REQ-052, REQ-018): sentence recognition does not bypass typed headers."""
    result = site.model("""\
        # T

        ^REQ-1 Requirement.

        | ID | Notes | Verifies |
        |---|---|---|
        | ^TST-1 | Details. Verifies REQ-1. | REQ-1 |
        | ^TST-2 | Details. | Details. Verifies REQ-1. |
        """)
    assert result.edges == {
        ("TST-1", "verifies", "REQ-1"),
        ("TST-2", "references", "REQ-1"),
    }
    assert any("invalid_relationship_cell" in c for c in result.codes)


def test_prose_endpoint_diagnostics(site):
    """TST-40 (REQ-052, REQ-017): normal endpoint and implicit subject diagnostics."""
    result = site.model("""\
        # T

        ^REQ-1 Requirement.

        ^TST-1 Details. Verifies REQ-2.

        Ordinary text. Verifies REQ-1.
        """)
    assert result.edges == set()
    assert {c.split(":")[-1] for c in result.codes} == {
        "undefined_reference",
        "missing_subject",
    }


def test_prose_generated_model(site):
    """TST-40 (REQ-052, REQ-050): generated native text has provenance, not byte offsets."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("data.json", '{"id":"TST-1", "target":"REQ-1"}')
    result = site.model(
        """\
        # T

        ^REQ-1 Requirement.

        ```{datatemplate:json} data.json

        ^{{ data.id }} Test. Verifies {{ data.target }}.
        ```
        """,
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TST-1", "verifies", "REQ-1")}
    occurrence = result.model["occurrences"][0]
    assert occurrence["location"]["column"] is None
    assert occurrence["generated"]["data"] == "data.json"


def test_prose_incremental_and_native_links(site):
    """TST-40 (REQ-052, REQ-037): incremental/parallel clean equivalence and links."""
    site.index("# T\n\n```{toctree}\nreq\ntest\n```\n")
    site.put("req.md", "# R\n\n^REQ-1 Requirement.\n")
    site.put("test.md", "# Tests\n\n^TST-1 Details. Verifies REQ-1.\n")
    result = site.build("html", strict=True, jobs=3)
    assert result.statuscode == 0, result.warnings
    assert "tracey-ref" in result.body("test") and "req.html#" in result.body("test")
    site.equals_clean(result)
    initial = site.build("tracey", strict=True, jobs=3)
    assert initial.edges == {("TST-1", "verifies", "REQ-1")}
    site.put("test.md", "# Tests\n\n^TST-1 Details. Verifies\nREQ-1.\n")
    result = site.build("tracey", strict=True, jobs=3)
    assert result.edges == {("TST-1", "verifies", "REQ-1")}
    site.equals_clean(result, "tracey", strict=True)


def test_prose_readonly_graphical_text(site):
    """TST-40 (REQ-052, REQ-046): graphical text stays generic."""
    site.put(
        "diagram.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text>Details. Verifies REQ-1.</text></svg>',
    )
    result = site.model(
        """\
        # T

        ^REQ-1 Requirement.

        ```{figure} diagram.svg
        ^FIG-1 Diagram.
        ```
        """,
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("FIG-1", "references", "REQ-1")}


def test_prose_embedded_rst(site):
    """TST-40 (REQ-052, REQ-043): same matcher for native rST observations."""
    result = site.model(
        """\
        # T

        ^REQ-1 Requirement.

        ```{eval-rst}
        ^TST-1 Details. Verifies
        REQ-1.
        ```
        """,
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TST-1", "verifies", "REQ-1")}


def test_problem_resolution_prose_and_table(site):
    """TST-15, TST-17, TST-40: distinct multilingual edges and evidence."""
    result = site.model(
        """\
        # Title

        ^BUG-1 Defect. Est corrigée par CHG-1.

        ^PRB-1 Problem. Wird gelöst durch CHG-1.

        ^ISS-1 Issue. È risolta da CHG-1.

        ^CHG-1 Change. Fixes BUG-1. Soluciona PRB-1. Règle ISS-1. Addresses ISS-1.

        | ID | Fixes | Fornisce una soluzione a | Resuelve |
        |---|---|---|---|
        | ^CHG-2 | BUG-1 | PRB-1 | ISS-1 |
        """,
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        (change, type_, target)
        for change in ("CHG-1", "CHG-2")
        for type_, target in (
            ("fixes", "BUG-1"),
            ("solves", "PRB-1"),
            ("resolves", "ISS-1"),
        )
    } | {("CHG-1", "addresses", "ISS-1")}
    for edge in result.model["relationships"]:
        if edge["source"] == "CHG-1" and edge["type"] != "addresses":
            assert {e["direction"] for e in edge["evidence"]} == {"forward", "inverse"}
            assert len(edge["evidence"]) == 2


def test_problem_resolution_inverse_table_headers(site):
    """TST-17 (REQ-018, REQ-019): inverse headers orient against the row."""
    result = site.model(
        """\
        # Title

        ^CHG-1 Change.

        | ID | Wird behoben durch | Est résolue par | Es resuelto por |
        |---|---|---|---|
        | ^ISS-1 | CHG-1 | CHG-1 | CHG-1 |
        """,
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("CHG-1", type_, "ISS-1") for type_ in ("fixes", "solves", "resolves")
    }
