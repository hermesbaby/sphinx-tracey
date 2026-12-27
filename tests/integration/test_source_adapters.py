"""Regression fixtures for the native source adapter contract."""

from __future__ import annotations

import pytest


@pytest.mark.parametrize("fence", ["```", ":::"])
def test_directive_list_table(site, fence):
    """Native table rows own references and typed declarations."""
    site.index(f"""
        # Scope

        ^REQ-001 Requirement.

        {fence}{{list-table}} ^TAB-001 Caption
        :header-rows: 1

        * - ID
          - Verifies
        * - ^TC-001 Task
          - REQ-001
        {fence}
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids == {"REQ-001": "paragraph", "TAB-001": "table", "TC-001": "row"}
    assert ("TC-001", "verifies", "REQ-001") in result.edges
    assert result.parents["TC-001"] == "TAB-001"


def test_glossary_entry(site):
    """An eligible glossary term identifies the whole entry."""
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{glossary}
        ^GLO-001 Term
            Definition mentioning REQ-001.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["GLO-001"] == "definition"
    assert ("GLO-001", "references", "REQ-001") in result.edges


def test_external_csv_table(site):
    """External CSV cells use native row scope and physical source provenance."""
    site.put("table.csv", 'ID,Verifies\r\n"^TC-001",REQ-001\r\n')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{csv-table} ^TAB-001 Caption
        :file: table.csv
        :header-rows: 1
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["TC-001"] == "row"
    assert ("TC-001", "verifies", "REQ-001") in result.edges
    artifact = next(a for a in result.model["artifacts"] if a["id"] == "TC-001")
    assert artifact["location"] == {"path": "table.csv", "line": 2, "column": 2}


def test_eval_rst(site):
    """An embedded rST block has authored definitions and native links."""
    site.index("""
        # Markdown

        ^REQ-001 Requirement.

        ```{eval-rst}
        ^TC-001 Verification.
        Verifies REQ-001.

        Literal ``^TC-002 REQ-001``.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["TC-001"] == "paragraph"
    assert "TC-002" not in result.ids
    assert [o["target"] for o in result.model["occurrences"]] == ["REQ-001"]


@pytest.mark.parametrize("external", [False, True])
def test_csv_allocation(site, external):
    """Allocation changes only physical CSV anchor bytes, preserving quoting."""
    from sphinx_tracey.cli import main

    data = b'ID,Description\r\n"^TC-000","first, quoted"\r\n"^TC-000","second"\r\n'
    base = b"# Title\r\n\r\n```{csv-table}\r\n:header-rows: 1\r\n"
    if external:
        site.put("table.csv", data)
        site.put("index.md", base + b":file: table.csv\r\n```\r\n")
        filename = "table.csv"
    else:
        site.put("index.md", base + b"\r\n" + data + b"```\r\n")
        filename = "index.md"
    before = site.read(filename)
    assert main(["allocate", str(site.src)]) == 0
    assert site.read(filename) == before.replace(b"^TC-000", b"^TC-001", 1).replace(
        b"^TC-000", b"^TC-002", 1
    )


def test_svg_placements(site):
    """Visible SVG labels are read-only generic references per placement."""
    site.put(
        "asset.svg",
        """<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">
        <metadata>REQ-003</metadata><text id="a">REQ-001 verifies ^REQ-004</text>
        <text id="b">REQ-<tspan>002</tspan></text></svg>""",
    )
    site.put(
        "unused.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-005</text></svg>',
    )
    site.index("""
        # Title

        ^REQ-001 One.

        ^REQ-002 Two.

        ```{figure} asset.svg
        ^FIG-001 First.
        ```

        ```{figure} asset.svg
        ^FIG-002 Second.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids == {
        "REQ-001": "paragraph",
        "REQ-002": "paragraph",
        "FIG-001": "figure",
        "FIG-002": "figure",
    }
    assert result.edges == {
        (f"FIG-00{i}", "references", f"REQ-00{j}") for i in (1, 2) for j in (1, 2)
    }
    assert len(result.model["occurrences"]) == 4
    assert {o["resource"]["locator"] for o in result.model["occurrences"]} == {
        "svg/a",
        "svg/b",
    }
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-002</text></svg>',
    )
    result = site.build("tracey", strict=True)
    assert len(result.model["occurrences"]) == 2
    site.equals_clean(result, "tracey", strict=True)


def test_datatemplate_readonly(site):
    """Native data rendering is semantic input, without generated byte positions."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("data.json", '{"id":"TC-001", "target":"REQ-001", "unused":"REQ-099"}')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{datatemplate:json} data.json

        ^{{ data.id }} Verification. Verifies {{ data.target }}.
        ```
        """)
    result = site.build("html", strict=True)
    assert result.statuscode == 0, result.warnings
    assert "TC-001" in result.html()
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["TC-001"] == "paragraph"
    artifact = next(a for a in result.model["artifacts"] if a["id"] == "TC-001")
    assert artifact["location"] == {"path": "index.md", "line": 6, "column": None}
    assert [o["target"] for o in result.model["occurrences"]] == ["REQ-001"]
    site.put("data.json", '{"id":"TC-000", "target":"REQ-001"}')
    from sphinx_tracey.cli import main

    before = site.snapshot()
    assert main(["allocate", str(site.src)]) != 0
    assert site.snapshot() == before


def test_design_scopes(site):
    """Recognized design component titles identify the entire container."""
    site.conf('extensions += ["sphinx_design"]')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ::::{card} ^CARD-001 Card

        REQ-001

        :::{dropdown} ^DROP-001 Dropdown

        REQ-001
        :::
        ::::
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.ids["CARD-001"] == "card"
    assert result.ids["DROP-001"] == "dropdown"
    assert result.parents["DROP-001"] == "CARD-001"
    assert ("CARD-001", "references", "REQ-001") in result.edges
    assert ("DROP-001", "references", "REQ-001") in result.edges


def test_native_diagram_sources(site):
    """Native UML/Mermaid label text participates without interpreting aliases."""
    site.conf('extensions += ["sphinxcontrib.plantuml", "sphinxcontrib.mermaid"]')
    site.put("external.puml", '@startuml\ncomponent "REQ-001" as REQ-099\n@enduml\n')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{uml} external.puml
        :caption: ^FIG-001 External.
        ```

        ```{mermaid}
        :caption: ^FIG-002 Embedded.

        flowchart LR
          REQ099["REQ-001"]
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("FIG-001", "references", "REQ-001"),
        ("FIG-002", "references", "REQ-001"),
    }
    assert len(result.model["occurrences"]) == 2


def test_drawio_editable_svg(site):
    """Compressed editable model is authoritative over SVG fallback."""
    import base64
    import html
    import urllib.parse
    import zlib

    xml = b'<mxGraphModel><root><mxCell id="42" value="REQ-001"/></root></mxGraphModel>'
    compressor = zlib.compressobj(wbits=-15)
    payload = (
        compressor.compress(urllib.parse.quote_from_bytes(xml, safe="").encode())
        + compressor.flush()
    )
    model = f'<mxfile><diagram id="p">{base64.b64encode(payload).decode()}</diagram></mxfile>'
    site.put(
        "asset.drawio.svg",
        f'<svg xmlns="http://www.w3.org/2000/svg" content="{html.escape(model, quote=True)}"><text>REQ-001 REQ-002</text></svg>',
    )
    site.put("asset.drawio", model)
    site.index("""
        # Title

        ^REQ-001 One.

        ^REQ-002 Two.

        ```{figure} asset.drawio.svg
        ^FIG-001 Editable.
        ```

        ```{figure} asset.drawio
        ^FIG-002 Model.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("FIG-001", "references", "REQ-001"),
        ("FIG-002", "references", "REQ-001"),
    }
    assert {o["resource"]["locator"] for o in result.model["occurrences"]} == {
        "drawio/p/42"
    }


def test_transitive_plantuml(site):
    """A local included resource is effective and tracked independently."""
    site.conf('extensions += ["sphinxcontrib.plantuml"]')
    site.put("sub/top.puml", " @startuml\n!include part.puml\n@enduml\n")
    site.put("sub/part.puml", 'component "REQ-001" as x\n')
    site.index("""
        # Title

        ^REQ-001 One.

        ^REQ-002 Two.

        ```{uml} sub/top.puml
        :caption: ^FIG-001 Diagram.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("FIG-001", "references", "REQ-001")}
    assert result.model["occurrences"][0]["resource"]["path"] == "sub/part.puml"
    site.put("sub/part.puml", 'component "REQ-002" as x\n')
    result = site.build("tracey", strict=True)
    assert result.edges == {("FIG-001", "references", "REQ-002")}
    site.equals_clean(result, "tracey", strict=True)


def test_datatemplate_dependencies(site):
    """External template and data edits invalidate generated semantic input."""
    site.conf(
        'extensions += ["sphinxcontrib.datatemplates"]\ntemplates_path = ["_templates"]'
    )
    site.put("data.json", '{"target":"REQ-001"}')
    site.put(
        "_templates/fragment.j2", "^TC-001 Verification.\nVerifies {{ data.target }}.\n"
    )
    site.put("_templates/table.j2", '{% include "fragment.j2" %}')
    site.index("""
        # Title

        ^REQ-001 First.

        ^REQ-002 Second.

        ```{datatemplate:json} data.json
        :template: table.j2
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert ("TC-001", "verifies", "REQ-001") in result.edges
    assert (
        result.model["occurrences"][0]["generated"]["template"] == "_templates/table.j2"
    )
    site.put("data.json", '{"target":"REQ-002"}')
    result = site.build("tracey", strict=True)
    assert ("TC-001", "verifies", "REQ-002") in result.edges
    site.put(
        "_templates/fragment.j2", "^TC-002 Verification.\nVerifies {{ data.target }}.\n"
    )
    result = site.build("tracey", strict=True)
    assert ("TC-002", "verifies", "REQ-002") in result.edges
    site.equals_clean(result, "tracey", strict=True)


def test_rst_allocation(site):
    """Native rST anchors are editable without altering surrounding syntax."""
    from sphinx_tracey.cli import main

    site.index("""
        # Title

        ```{eval-rst}
        ^TC-000 First.

        **^TC-000** Second.

        Literal ``^TC-000``.
        ```
        """)
    before = site.read()
    assert main(["allocate", str(site.src)]) == 0
    assert site.read() == before.replace(b"^TC-000", b"^TC-001", 1).replace(
        b"^TC-000", b"^TC-002", 1
    )


def test_unknown_wrapper(site):
    """Eligible nested text is recognized; unknown wrapper identity is denied."""
    site.put(
        "foreign.py",
        """
        from docutils import nodes
        from docutils.parsers.rst import Directive
        class Wrapper(Directive):
            has_content = True
            def run(self):
                node = nodes.container()
                self.state.nested_parse(self.content, self.content_offset, node)
                return [node]
        def setup(app):
            app.add_directive("foreign-wrapper", Wrapper)
        """,
    )
    site.conf('import sys; sys.path.insert(0, ".")\nextensions += ["foreign"]')
    site.index("""
        # Title

        ```{foreign-wrapper}
        ^REQ-001 Requirement.
        ```

        ^WRAP-001
        """)
    from sys import modules, path

    path.insert(0, str(site.src))
    try:
        result = site.build("tracey", strict=True)
        assert result.ids == {"REQ-001": "paragraph"}
        assert "unsupported_context" in result.warnings
    finally:
        path.remove(str(site.src))
        modules.pop("foreign", None)
