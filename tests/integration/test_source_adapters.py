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


@pytest.mark.parametrize("fence", ["```", ":::"])
def test_eval_rst(site, fence):
    """An embedded rST block has authored definitions and native links."""
    site.index(f"""
        # Markdown

        ^REQ-001 Requirement.

        {fence}{{eval-rst}}
        ^TC-001 Verification.
        Verifies REQ-001.

        Literal ``^TC-002 REQ-001``.
        {fence}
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
    site.put("_templates/table.j2", '{% set name = "fragment.j2" %}{% include name %}')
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


def test_parallel_resources_and_templates(site):
    """Worker records merge to the same effective references as serial reading."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-001</text></svg>',
    )
    site.put("data.json", '{"id":"TC-001"}')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{toctree}
        first
        second
        ```
        """)
    site.put(
        "first.md",
        """
        # First

        ```{datatemplate:json} data.json

        ^{{ data.id }} Test.
        Verifies REQ-001.
        ```

        ```{figure} asset.svg
        ^FIG-001 First.
        ```
        """,
    )
    site.put(
        "second.md",
        """
        # Second

        ```{figure} asset.svg
        ^FIG-002 Second.
        ```
        """,
    )
    result = site.build("tracey", strict=True, jobs=2)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("TC-001", "verifies", "REQ-001"),
        ("FIG-001", "references", "REQ-001"),
        ("FIG-002", "references", "REQ-001"),
    }
    site.equals_clean(result, "tracey", strict=True)


@pytest.mark.parametrize(
    ("directive", "filename", "data", "expression"),
    [
        ("json", "data.json", '{"id":"TC-001"}', "data.id"),
        ("yaml", "data.yaml", "id: TC-001", "data.id"),
        ("csv", "data.csv", "TC-001\n", "data[0][0]"),
        ("xml", "data.xml", "<item id='TC-001'/>", "data.attrib.id"),
        ("nodata", "", "", "'TC-001'"),
    ],
)
def test_datatemplate_native_loaders(site, directive, filename, data, expression):
    """Native loader variations share the same semantic adapter."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    if filename:
        site.put(filename, data)
    site.index(f"""
        # Title

        ^REQ-001 Requirement.

        ```{{datatemplate:{directive}}} {filename}

        ^{{{{ {expression} }}}} Verification.
        Verifies REQ-001.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert ("TC-001", "verifies", "REQ-001") in result.edges


def test_generated_duplicate(site):
    """Repeated generated identities are never silently merged."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.index("""
        # Title

        ```{datatemplate:nodata}
        ^TC-001 First.
        ```

        ```{datatemplate:nodata}
        ^TC-001 Second.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode != 0
    assert "duplicate_id" in result.warnings


@pytest.mark.pdf
def test_datatemplate_pdf(site):
    """A generated definition is a real PDF destination, not a byte-edit span."""
    import os
    import shutil

    from pypdf import PdfReader
    from test_rendering import compile_pdf

    if not shutil.which("latexmk") or not shutil.which("pdflatex"):
        if os.environ.get("TRACEY_REQUIRE_PDF"):
            pytest.fail("TinyTeX required")
        pytest.skip("needs latexmk and pdflatex")
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{datatemplate:nodata}
        ^TC-001 Verification.
        Verifies REQ-001.
        ```

        The result is TC-001.
        """)
    result = site.build("latex", strict=True)
    assert result.statuscode == 0, result.warnings
    reader = PdfReader(compile_pdf(result.out, "fixture"))
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "[TC-001]" in text
    import re

    aux = (result.out / "fixture.aux").read_text(encoding="utf-8")
    label = re.search(
        r"\\newlabel\{index:TC-001\}\{\{.*?\}\{\d+\}\{.*?\}\{([^{}]+)\}\{\}\}", aux
    )
    assert label and label[1] in reader.named_destinations


def test_svg_unsafe_xml(site):
    """Unsafe XML cannot inject data or invent semantic references."""
    site.put(
        "asset.svg",
        '<!DOCTYPE svg [<!ENTITY x SYSTEM "file:///etc/passwd">]><svg xmlns="http://www.w3.org/2000/svg"><text>&x;</text></svg>',
    )
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{figure} asset.svg
        ^FIG-001 Unsafe.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode != 0
    assert "DTD and entities are not permitted" in result.warnings
    assert result.model["occurrences"] == []


def test_datatemplate_dbm(site):
    """Native DBM loading is read-only, including its platform-specific files."""
    import dbm.dumb

    with dbm.dumb.open(str(site.src / "data.dbm"), "c") as data:
        data[b"id"] = b"TC-001"
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{datatemplate:dbm} data.dbm

        ^{{ data["id"].decode() }} Verification.
        Verifies REQ-001.
        ```
        """)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert ("TC-001", "verifies", "REQ-001") in result.edges


def test_datatemplate_import(site, monkeypatch):
    """Only the native configured extension imports the supplied data module."""
    from sys import modules, path

    site.put("tracey_test_data.py", 'id = "TC-001"\n')
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{datatemplate:import-module} tracey_test_data

        ^{{ data.id }} Verification.
        Verifies REQ-001.
        ```
        """)
    path.insert(0, str(site.src))
    try:
        # Import caches are native behavior; no source write-back is allowed.
        import sys

        monkeypatch.setattr(sys, "dont_write_bytecode", True)
        result = site.build("tracey", strict=True)
        assert result.statuscode == 0, result.warnings
        assert ("TC-001", "verifies", "REQ-001") in result.edges
    finally:
        path.remove(str(site.src))
        modules.pop("tracey_test_data", None)


def test_csv_dialect_multiline(site):
    """Native delimiter and quote characters preserve multiline physical bytes."""
    from sphinx_tracey.cli import main

    data = b"ID;Description\r\n\x27^TC-000\x27;\x27line one\r\nline two; with delimiter\x27\r\n\x27^TC-000\x27;second\r\n"
    site.put("table.csv", data)
    site.index("""
        # Title

        ```{csv-table}
        :file: table.csv
        :header-rows: 1
        :delim: ;
        :quote: U+0027
        ```
        """)
    assert main(["allocate", str(site.src)]) == 0
    assert site.read("table.csv") == data.replace(b"^TC-000", b"^TC-001", 1).replace(
        b"^TC-000", b"^TC-002", 1
    )


def test_svg_noneditable_allocation(site):
    """An allocator cannot interpret caret candidates in graphical content."""
    from sphinx_tracey.cli import main

    asset = (
        b'<svg xmlns="http://www.w3.org/2000/svg"><text>^REQ-000 REQ-001</text></svg>'
    )
    site.put("asset.svg", asset)
    site.index("""
        # Title

        ^REQ-001 Existing.

        ^REQ-000 New.

        ```{figure} asset.svg
        ^FIG-001 Graphical.
        ```
        """)
    assert main(["allocate", str(site.src)]) == 0
    assert site.read("asset.svg") == asset
    assert b"^REQ-002 New." in site.read()


def test_invalid_csv_blocks_allocation(site):
    """A failed native table is not mistaken for an empty semantic source."""
    from sphinx_tracey.cli import main

    site.put("table.csv", 'ID,Description\n"^TC-000,unterminated\n')
    site.index("""
        # Title

        ^REQ-000 New.

        ```{csv-table}
        :file: table.csv
        :header-rows: 1
        ```
        """)
    before = site.snapshot()
    assert main(["allocate", str(site.src)]) != 0
    assert site.snapshot() == before


def test_graphical_view_provenance(site):
    """Trace index displays resource provenance with native owner destinations."""
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text id="a">REQ-001</text></svg>',
    )
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{figure} asset.svg
        ^FIG-001 Figure.
        ```

        ```{tracey-index}
        :family: REQ
        :columns: id,incoming,provenance
        ```
        """)
    result = site.build("html", strict=True)
    assert result.statuscode == 0, result.warnings
    assert "asset.svg (svg/a, text 1)" in result.body()
    assert 'href="#FIG-001"' in result.body()
    model = site.build("tracey", strict=True)
    assert len(model.model["occurrences"]) == 1


def test_graphical_view_invalidation(site):
    """Changing only a native locator updates views in other documents."""
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text id="a">REQ-001</text></svg>',
    )
    site.index("""
        # Title

        ^REQ-001 Requirement.

        ```{toctree}
        view
        ```

        ```{figure} asset.svg
        ^FIG-001 Figure.
        ```
        """)
    site.put(
        "view.md",
        """
        # View

        ```{tracey-index}
        :family: REQ
        :columns: id,provenance
        ```
        """,
    )
    result = site.build("html", strict=True)
    assert result.statuscode == 0, result.warnings
    assert "asset.svg (svg/a, text 1)" in result.body("view")
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text id="b">REQ-001</text></svg>',
    )
    result = site.build("html", strict=True)
    assert "asset.svg (svg/b, text 1)" in result.body("view")
    site.equals_clean(result, "html", strict=True)
