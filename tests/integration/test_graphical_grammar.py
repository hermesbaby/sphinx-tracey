"""Visible graphical labels, unsupported grammar and read-only provenance."""

import pytest


@pytest.mark.parametrize(
    "directive, code, expected",
    [
        (
            "uml",
            'component "REQ-001\\nREQ-002" as REQ-099\n'
            "A <-- B : REQ-003\n"
            'participant "before \\"quoted\\" REQ-004" as hidden\n'
            "legend\nREQ-005\nendlegend\n"
            "' REQ-098\n",
            {"REQ-001", "REQ-002", "REQ-003", "REQ-004", "REQ-005"},
        ),
        (
            "mermaid",
            'flowchart LR\nA["REQ-001 [text] REQ-002"] -->|REQ-003| B\n'
            'C["`REQ-004\nREQ-005`"]\n'
            "classDef c fill:#fff,foo:REQ-098[REQ-099]\n"
            'click A "https://example.invalid/REQ-097" "REQ-096"\n',
            {"REQ-001", "REQ-002", "REQ-003", "REQ-004", "REQ-005"},
        ),
        (
            "mermaid",
            'flowchart LR\nA["<span title=REQ-098>REQ-001</span>"] -->|REQ-002 [caption]| B\n'
            'B["<span style=display:none>REQ-099</span>REQ-003"]',
            {"REQ-001", "REQ-002", "REQ-003"},
        ),
        (
            "mermaid",
            "sequenceDiagram\nparticipant REQ-001\n"
            "participant hidden as REQ-002\nloop REQ-003\n"
            "hidden-->>REQ-001: REQ-004\nend\n",
            {"REQ-001", "REQ-002", "REQ-003", "REQ-004"},
        ),
    ],
)
def test_visible_labels_are_lexed_without_aliases(site, directive, code, expected):
    """TST-34 (REQ-045, REQ-046, REQ-048): escaped and multiline label grammar."""
    site.conf('extensions += ["sphinxcontrib.plantuml", "sphinxcontrib.mermaid"]')
    definitions = "\n\n".join(f"^{word} Definition." for word in sorted(expected))
    site.index(
        f"# Title\n\n{definitions}\n\n```{{{directive}}}\n"
        f":caption: ^FIG-001 Diagram.\n\n{code}\n```\n"
    )
    before = site.snapshot()
    model = site.model(strict=True)
    assert model.statuscode == 0, model.warnings
    assert model.edges == {("FIG-001", "references", word) for word in expected}
    assert [o["target"] for o in model.model["occurrences"]].count("REQ-001") == 1
    assert {o["target"] for o in model.model["occurrences"]} == expected
    assert site.snapshot() == before


@pytest.mark.parametrize(
    "directive, code",
    [
        ("mermaid", "gantt\n    title REQ-001\n    REQ-002 :a, 2026-01-01, 1d"),
        ("mermaid", 'flowchart LR\nA@{ shape: rect, label: "REQ-001" }'),
        ("uml", '@startuml\n!if (1)\ncomponent "REQ-001" as A\n!endif\n@enduml'),
        ("uml", 'component "REQ-001'),
    ],
)
def test_unsupported_visible_grammar_is_diagnosed(site, directive, code):
    """TST-34 (REQ-045, REQ-048): unsupported variants never imply completeness."""
    site.conf('extensions += ["sphinxcontrib.plantuml", "sphinxcontrib.mermaid"]')
    site.index(
        "# Title\n\n^REQ-001 Definition.\n\n^REQ-002 Definition.\n\n"
        f"```{{{directive}}}\n:caption: ^FIG-001 Diagram.\n\n{code}\n```\n"
    )
    result = site.model(strict=True)
    assert result.statuscode != 0
    assert "unsupported_context" in result.warnings
    assert not result.model["occurrences"]


def test_svg_hidden_text_and_visible_fallback(site):
    """TST-35 (REQ-048): inline visibility and hidden fallback are not evidence."""
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg">'
        '<text style="display: none !important">REQ-099</text>'
        '<foreignObject><div hidden="hidden">REQ-098</div><div>REQ-001</div></foreignObject>'
        '<switch><foreignObject display="none">REQ-097</foreignObject><text>REQ-002</text></switch>'
        "</svg>",
    )
    site.index(
        "# T\n\n^REQ-001 First.\n\n^REQ-002 Second.\n\n```{figure} asset.svg\n^FIG-001 Figure.\n```\n"
    )
    result = site.model(strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {
        ("FIG-001", "references", word) for word in ("REQ-001", "REQ-002")
    }


def test_drawio_hidden_layer_is_not_visible(site):
    """TST-35 (REQ-048): hidden logical layers and their children are excluded."""
    site.put(
        "asset.drawio",
        '<mxfile><diagram id="p"><mxGraphModel><root>'
        '<mxCell id="0"/><mxCell id="1" parent="0"/>'
        '<mxCell id="hidden" parent="0" visible="0"/>'
        '<mxCell id="a" parent="hidden" value="REQ-099"/>'
        '<object id="b" label="REQ-098"><mxCell parent="hidden" /></object>'
        '<mxCell id="c" parent="1" value="REQ-001"/>'
        "</root></mxGraphModel></diagram></mxfile>",
    )
    site.index(
        "# T\n\n^REQ-001 Definition.\n\n```{figure} asset.drawio\n^FIG-001 Figure.\n```\n"
    )
    result = site.model(strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("FIG-001", "references", "REQ-001")}
