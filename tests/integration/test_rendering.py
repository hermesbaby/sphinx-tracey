"""Output of real builders."""

from __future__ import annotations

import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest
from sphinx.util.inventory import InventoryFile

BOOK = {
    "index.md": """\
        # Book ^DOC-001

        Start with REQ-001 and req-001, see {ref}`REQ-002` and {numref}`FIG-001`.

        ```{toctree}
        :numbered:
        reqs
        tests
        ```
        """,
    "reqs.md": """\
        # Requirements

        ## Login ^REQ-001

        Text with [native](#login-req-001).

        ## ^REQ-002 Logout after REQ-001

        | ID | Text |
        |---|---|
        | ^req-001 | lower |
        | ^REQ:003 | [bracket] |

        ^TAB-001

        ```{figure} dot.png
        Figure caption for REQ-001 ^FIG-001
        ```

        - ^LI-001 item REQ-002
        """,
    "tests.md": """\
        # Tests

        | ID | Verifies |
        |---|---|
        | ^TC-001 | REQ-001, REQ:003 |
        | TC-009 | |
        | ^TC-010 | |
        | ^TC-002 | is verified by TC-010 |

        ```python
        print("REQ-001")
        ```

        ^LST-001

        > Quote FIG-001 ^Q-001
        """,
}
DIAGNOSTICS = [
    "11:similar_family",
    "12:mixed_delimiters",
    "6:undefined_reference",
    "8:relationship_conflict",
]
PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de0000000c4944415408d763f8"
    "cfc000000301010018dd8db00000000049454e44ae426082"
)


@pytest.fixture
def book(site):
    site.conf("numfig = True\nmyst_heading_anchors = 3\n")
    site.put("dot.png", PNG)
    for name, text in BOOK.items():
        site.put(name, text)
    return site


class Links(HTMLParser):
    """Collect identifiers and internal link targets."""

    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.stack = [], [], 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            assert self.stack == 0, "nested link"
            self.stack += 1
            self.links.append(attrs.get("href", ""))

    def handle_endtag(self, tag):
        self.stack -= tag == "a"


def test_html_links(book):
    """TST-19 (REQ-005, REQ-022, REQ-023, REQ-024): visible IDs, exact destinations."""
    result = book.build()
    assert result.codes == DIAGNOSTICS
    pages = {name: Links(result.html(name)) for name in ("index", "reqs", "tests")}
    for name, page in pages.items():
        assert len(page.ids) == len(set(page.ids)), name
        for link in page.links:
            target, _, anchor = link.partition("#")
            if anchor and "://" not in link:
                assert anchor in pages[target.removesuffix(".html") or name].ids, link
    index = result.body("index")
    assert 'href="reqs.html#REQ-001"' in index and 'href="reqs.html#req-001"' in index
    assert '<h1>Book <span class="tracey-id">[DOC-001]</span>' in index
    # Native labels, titles and numbers.
    assert (
        'href="reqs.html#REQ-002"><span class="std std-ref">Logout after REQ-001</span>'
        in index
    )
    assert re.search(
        r'href="reqs.html#(id\d+|FIG-001)"><span class="std std-numref">Fig. 1.1', index
    )
    reqs = result.body("reqs")
    # The authored placement is preserved, the native heading anchor as well.
    assert '<span class="tracey-id">[REQ-002]</span> Logout after' in reqs
    assert 'id="login-req-001"' in reqs and 'id="logout-after-req-001"' not in reqs
    assert '<span class="tracey-id">[REQ:003]</span>' in reqs
    assert '<table class="docutils align-default" id="TAB-001">' in reqs
    # Tooltips show titles.
    assert 'href="#REQ-002" title="Logout after REQ-001"' in reqs
    assert "tracey-undefined" in result.body("tests")
    assert (result.out / "_static" / "tracey.css").exists()


def test_native_inventories(book):
    """TST-19 (REQ-023): labels for native roles, objects for the search."""
    result = book.build()
    with (result.out / "objects.inv").open("rb") as file:
        inventory = InventoryFile.load(file, "", lambda a, b: b)
    assert {"req-002", "fig-001", "tc-001"} <= set(inventory["std:label"])
    # Native labels cannot distinguish case, therefore neither is offered.
    assert "req-001" not in inventory["std:label"]
    assert {"REQ-001", "req-001", "REQ:003"} <= set(inventory["tracey:item"])


def test_native_documents_are_unchanged(make_site):
    """TST-07, TST-19 (REQ-023): documents without the syntax render identically."""
    source = Path(__file__).parents[2] / "docs/_listings/historical/docs"
    if not source.is_dir():
        pytest.skip("no documentation")
    outputs = []
    for extension in ("myst_parser", "sphinx_tracey"):
        site = make_site(extension)
        shutil.copytree(source, site.src, dirs_exist_ok=True)
        site.conf(
            'html_theme = "basic"\nmyst_heading_anchors = 3\n'
            'myst_enable_extensions += ["smartquotes", "replacements"]\n'
            'myst_substitutions = {"a": "text **bold** 2.0"}\n'
            f'extensions = ["{extension}"]\n'
        )
        site.put(
            "extra.md",
            "# Extra {{ a }} \\^2\n\nAn {{ a }} \\^2 x^2 &#94;\n"
            "~~s~~ <b>b</b> `c` -- UTF-8\n\n"
            "Notes [^REQ-001], [^a] and [^1]^2.\n\n"
            "[^REQ-001]: Identifier\n[^a]: Word\n[^1]: Number\n",
        )
        result = site.build()
        assert "[tracey." not in result.warnings
        outputs.append(
            {
                path.relative_to(result.out): re.sub(
                    r"\n[^\n]*tracey\.css[^\n]*", "", path.read_text(encoding="utf-8")
                )
                for path in result.out.rglob("*.html")
            }
        )
    assert len(outputs[0]) > 90
    assert outputs[0] == outputs[1]


def test_native_label_collision(site):
    """TST-19 (REQ-023): authored labels win and the conflict is reported."""
    site.index(
        "# Title\n\n(req-001)=\n## Other\n\nText\n\n## Section ^REQ-001\n\nREQ-001\n"
        "{ref}`req-001`\n"
    )
    result = site.build()
    assert result.codes == ["8:anchor_collision"]
    assert 'href="#REQ-001"' in result.body()
    assert '<span class="std std-ref">Other</span>' in result.body()


def test_identifiers_in_lower_case_avoid_native_ids(site):
    """TST-19 (REQ-023)."""
    site.index("# Title\n\n## req 1\n\n^req-1 Text\n\n^A-1 req-1\n")
    page = Links(site.build().html())
    assert "tracey-req-1" in page.ids and "#tracey-req-1" in page.links


def test_id_format(site):
    """TST-19 (REQ-022): presentation only."""
    site.conf('tracey_id_format = "<{id}>"')
    site.index("# Title\n\n^REQ-001 Text REQ-001\n")
    assert (
        '<span class="tracey-id">&lt;REQ-001&gt;</span> Text <a' in site.build().body()
    )


@pytest.mark.parametrize(
    "builder",
    [
        "dirhtml",
        "singlehtml",
        "text",
        "man",
        "latex",
        "epub",
        "texinfo",
        "xml",
        "gettext",
        "tracey",
    ],
)
def test_all_builders(book, builder):
    """TST-19 (REQ-023, REQ-024, REQ-025): the semantics are independent of the builder."""
    if builder == "epub":
        book.conf(
            "numfig = True\nmyst_heading_anchors = 3\nepub_identifier = 'urn:x'\n"
        )
    result = book.build(builder)
    assert result.codes == DIAGNOSTICS
    others = [
        w
        for w in result.warnings.splitlines()
        if w and "[tracey." not in w and "conf value" not in w and "epub" not in w
    ]
    assert others == []


def test_translation(site):
    """TST-19 (REQ-019, REQ-023): the authored language defines the semantics."""
    source = (
        "# Title ^DOC-001\n\n^REQ-001 The system logs, see TC-001.\n\n"
        "## Test ^TC-001\n\nVerifies REQ-001.\n\nUntranslated REQ-001.\n"
    )
    site.index(source)
    expected = site.model().model
    catalog = {
        "Title ^DOC-001": "Titel ^DOC-001",
        "^REQ-001 The system logs, see TC-001.": "Das System protokolliert, TC-001. ^REQ-001",
        "Verifies REQ-001.": "Prüft REQ-001.",
        "Test ^TC-001": "Prüfung ^TC-001",
    }
    entries = "".join(f'msgid "{k}"\nmsgstr "{v}"\n\n' for k, v in catalog.items())
    site.put(
        "locale/de/LC_MESSAGES/index.po",
        'msgid ""\nmsgstr "Content-Type: text/plain; charset=UTF-8\\n"\n\n' + entries,
    )
    from babel.messages import mofile, pofile

    po = site.src / "locale/de/LC_MESSAGES/index.po"
    with po.open("rb") as source_file, po.with_suffix(".mo").open("wb") as target:
        mofile.write_mo(target, pofile.read_po(source_file))
    site.conf('language = "de"\nlocale_dirs = ["locale"]\n')
    result = site.build()
    assert result.warnings == ""
    body = result.body()
    assert '<h1>Titel <span class="tracey-id">[DOC-001]</span>' in body
    assert 'id="REQ-001"' in body and "[REQ-001]</span></p>" in body
    assert "Prüft <a" in body and "Untranslated <a" in body
    assert 'id="TC-001"' in body
    assert site.model().model == expected


def test_gettext_catalog_roundtrip(site):
    """TST-19 (REQ-019, REQ-023): native gettext retains authoritative claims."""
    from babel.messages import mofile, pofile

    site.index(
        "# Book ^DOC-001\n\n"
        "## Requirement ^REQ-001\n\n"
        "The system logs.\n\n"
        "## Test ^TC-001\n\n"
        "REQ-001 is verified by TC-001.\n"
    )
    site.conf('locale_dirs = ["_locales"]\ngettext_compact = False\n')
    original = site.model(strict=True)
    assert original.statuscode == 0
    extracted = site.build("gettext", strict=True)
    assert extracted.statuscode == 0, extracted.warnings
    with (extracted.out / "index.pot").open("rb") as stream:
        catalog = pofile.read_po(stream, locale="fr")
    translations = {
        "Book ^DOC-001": "Livre ^DOC-001",
        "Requirement ^REQ-001": "Exigence ^REQ-001",
        "Test ^TC-001": "Essai ^TC-001",
        "REQ-001 is verified by TC-001.": "REQ-001 est vérifiée par TC-001.",
    }
    for message, translated in translations.items():
        assert catalog.get(message) is not None, message
        catalog[message].string = translated
    po = site.put("_locales/fr/LC_MESSAGES/index.po")
    with po.open("wb") as stream:
        pofile.write_po(stream, catalog)
    with po.with_suffix(".mo").open("wb") as stream:
        mofile.write_mo(stream, catalog)
    site.conf('language = "fr"\nlocale_dirs = ["_locales"]\ngettext_compact = False\n')
    localized = site.build(strict=True)
    assert localized.statuscode == 0, localized.warnings
    assert "Livre" in localized.body() and "est vérifiée par" in localized.body()
    assert 'id="REQ-001"' in localized.body() and 'id="TC-001"' in localized.body()
    assert ("TC-001", "verifies", "REQ-001") in original.edges
    assert site.model(strict=True).model == original.model


VIEWS = """\
# Title

```{tracey-next-id}
```

```{tracey-index}
:columns: id, title, document, family, scope, outgoing, incoming
:family: REQ
```

```{tracey-list}
:id: "*-01*"
:sort: document
```

```{tracey-matrix}
:rows: TC
:columns: REQ
:type: verifies
```

```{tracey-matrix}
:rows: REQ
:columns: TC
:type: verifies
:direction: incoming
:within: REQ-010
```

```{tracey-list}
:family: XYZ
```

```{tracey-list}
:within: XYZ-1
```

## ^REQ-010 Ten

^REQ-2 Two, see TC-1

LOGIN

^LOGIN Singleton

## Test ^TC-1

Verifies REQ-2, REQ-010.
"""


def cells(html):
    rows = re.findall(r"<tr.*?</tr>", html, re.DOTALL)
    return [
        [
            " ".join(re.sub("<.*?>", "", c).split())
            for c in re.findall(r"<t[dh].*?</t[dh]>", row, re.DOTALL)
        ]
        for row in rows
    ]


@pytest.mark.parametrize(
    "suffix", ["next-id", "index", "list", "matrix", "report", "explorer"]
)
def test_legacy_directive_name_is_not_registered(site, suffix):
    """TST-20 (REQ-023): no compatibility aliases for pre-release names."""
    name = f"trace-{suffix}"
    site.index(f"# Title\n\n```{{{name}}}\n```\n")
    result = site.build(strict=True)
    assert result.statuscode != 0
    assert name in result.warnings
    assert "Unknown directive" in result.warnings


def test_directive_namespace():
    """TST-20 (REQ-023): all public directives share the Tracey namespace."""
    from sphinx_tracey.views import DIRECTIVES

    assert set(DIRECTIVES) == {
        "tracey-next-id",
        "tracey-index",
        "tracey-list",
        "tracey-matrix",
        "tracey-report",
        "tracey-explorer",
    }


def test_views(site):
    """TST-20 (REQ-025, REQ-026): deterministic views without authored occurrences."""
    site.index(VIEWS)
    result = site.build()
    assert result.warnings == ""
    tables = re.findall(r"<table.*?</table>", result.body(), re.DOTALL)
    assert cells(tables[0]) == [
        ["Family", "Next ID", "Last ID", "Items"],
        ["REQ", "REQ-011", "REQ-010", "2"],
        ["TC", "TC-2", "TC-1", "1"],
    ]
    assert cells(tables[1]) == [
        ["ID", "Title", "Document", "Family", "Scope", "Outgoing", "Incoming"],
        [
            "REQ-2",
            "Two, see TC-1",
            "Title",
            "REQ",
            "paragraph",
            "references: TC-1",
            "verifies: TC-1",
        ],
        [
            "REQ-010",
            "Ten",
            "Title",
            "REQ",
            "section",
            "references: LOGIN",
            "verifies: TC-1",
        ],
    ]
    assert cells(tables[2]) == [
        ["", "REQ-2", "REQ-010", "Total"],
        ["TC-1", "×", "×", "2"],
        ["Total", "1", "1", "2"],
    ]
    assert cells(tables[3]) == [
        ["", "TC-1", "Total"],
        ["REQ-2", "×", "1"],
        ["Total", "1", "1"],
    ]
    assert "No matching items." in result.body()
    assert "Unknown item XYZ-1." in result.body()
    model = site.model()
    assert len(model.model["occurrences"]) == 4
    assert model.model["valid"] is True


@pytest.mark.parametrize("reserved_by_reference", [False, True])
def test_next_id_at_numerical_limit(site, reserved_by_reference):
    """TST-20 (REQ-010, REQ-026): never advertise an invalid next ID."""
    limit = "REQ-" + "9" * 18
    last = "REQ-" + str(10**18 - 2)
    occupied = f"Reserved {limit}." if reserved_by_reference else f"^{limit} Last"
    site.index(
        f"# Title\n\n^{last} Prior\n\n{occupied}\n\n"
        "^TC-009 Test\n\n```{tracey-next-id}\n```\n"
    )
    result = site.build(strict=not reserved_by_reference)
    assert result.statuscode == 0
    table = re.search(r"<table.*?</table>", result.body(), re.DOTALL).group()
    assert cells(table) == [
        ["Family", "Next ID", "Last ID", "Items"],
        [
            "REQ",
            "Exhausted",
            last if reserved_by_reference else limit,
            "1" if reserved_by_reference else "2",
        ],
        ["TC", "TC-010", "TC-009", "1"],
    ]
    assert "REQ-1000000000000000000" not in result.body()
    # The final valid slot is still offered before it has been reserved.
    site.index(f"# Title\n\n^{last} Prior\n\n```{{tracey-next-id}}\n```\n")
    result = site.build(strict=True)
    assert result.statuscode == 0
    table = re.search(r"<table.*?</table>", result.body(), re.DOTALL).group()
    assert cells(table)[1] == ["REQ", limit, last, "1"]


@pytest.mark.parametrize(
    "options",
    [
        ":columns: id, price",
        ":family: -",
        ":sort: size",
        ":family: A,,B",
        ":unknown: x",
    ],
)
def test_invalid_view_options(site, options):
    """TST-20 (REQ-021, REQ-026)."""
    site.index(f"# Title\n\n```{{tracey-index}}\n{options}\n```\n")
    assert site.build(strict=True).statuscode == 1


def test_incomplete_matrix(site):
    """TST-20 (REQ-026)."""
    site.index("# Title\n\n```{tracey-matrix}\n:rows: A\n```\n")
    assert "needs the option :columns:" in site.build().warnings


def test_export(site):
    """TST-20 (REQ-025): complete, versioned and deterministic."""
    result = site.model(
        "# T\n\n^REQ-001 One\n\n^REQ-000 New\n\n^TC-001 See REQ-001 REQ-9\n"
    )
    model = result.model
    assert model["schema_version"] == 1 and model["project"] == "Fixture"
    assert model["valid"] is True
    assert [p["id"] for p in model["pending"]] == ["REQ-000"]
    assert [d["code"] for d in model["diagnostics"]] == [
        "tracey.pending_allocation",
        "tracey.undefined_reference",
    ]
    first = (result.out / "tracey.json").read_bytes()
    assert (site.model().out / "tracey.json").read_bytes() == first


def test_strict_mode_and_suppression(site):
    """TST-02 (REQ-021): native handling of warnings."""
    site.index("# Title\n\n^REQ- x\n")
    assert site.build().statuscode == 0
    assert site.build(name="strict", strict=True).statuscode == 1
    site.conf('suppress_warnings = ["tracey.malformed_definition"]')
    assert site.build(name="strict", strict=True).statuscode == 0


def test_configuration(site):
    """TST-15 (REQ-018, REQ-019, REQ-027): project settings reach the model."""
    site.conf("""
        tracey_relationships = {"mitigates": {"forward": ["mitigates"], "neutral": ["Mitigation"],
                                              "families": [("DD", "RSK")]}}
        tracey_conjunctions = ["plus"]
        tracey_constraints = [{"family": "RSK", "type": "mitigates"}]
        """)
    result = site.model("""\
        # Title

        | ID | Mitigation | Verifies |
        |---|---|---|
        | ^DD-1 | RSK-1 | |
        | ^RSK-1 | | is verified by TC-1 |
        | ^RSK-2 | mitigates RSK-1 | text |
        | ^TC-1 | – | RSK-1 plus RSK-2 |
        | none | text | text |
        """)
    assert result.edges == {
        ("DD-1", "mitigates", "RSK-1"),
        ("TC-1", "verifies", "RSK-1"),
        ("TC-1", "verifies", "RSK-2"),
        # Rejected declarations remain ordinary mentions.
        ("RSK-1", "references", "TC-1"),
        ("RSK-2", "references", "RSK-1"),
    }
    assert result.codes == [
        "6:relationship_conflict",
        "7:constraint_violation",
        "7:invalid_relationship_cell",
        "7:relationship_conflict",
    ]
    site.conf('tracey_relationships = {"x": 1}\ntracey_id_format = "x"')
    result = site.model("# Title\n\n^REQ-001 x\n")
    assert result.codes == ["invalid_configuration"] * 2


def test_mixed_language_relationship_model(site):
    """TST-15, TST-17 (REQ-016, REQ-017, REQ-018, REQ-019): multilingual evidence."""
    from sphinx_tracey.relationship_vocabulary import LANGUAGE_PACKS

    declarations = []
    expected = {}
    for language in LANGUAGE_PACKS.values():
        for key, (forward, inverse) in language.items():
            for phrase in forward:
                declarations.append(f"A-001 {phrase} B-001.")
                expected.setdefault(key, []).append((phrase, "forward"))
            for phrase in inverse:
                declarations.append(f"B-001 {phrase} A-001.")
                expected.setdefault(key, []).append((phrase, "inverse"))
    result = site.model(
        "# Book\n\n^A-001 Source\n\n^B-001 Target\n\n" + "\n".join(declarations) + "\n",
        strict=True,
    )
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("A-001", key, "B-001") for key in expected}
    for relationship in result.model["relationships"]:
        evidence = [(e["phrase"], e["direction"]) for e in relationship["evidence"]]
        assert evidence == expected[relationship["type"]]

    table = site.model(
        """\
        # Book

        | ID | Valide | Es mitigada por | È giustificata da |
        |---|---|---|---|
        | ^A-001 | B-001 et C-001 | D-001 | E-001 |

        ^B-001 Requirement

        ^C-001 Requirement

        ^D-001 Control

        ^E-001 Rationale
        """,
        strict=True,
    )
    assert table.statuscode == 0, table.warnings
    assert table.edges == {
        ("A-001", "validates", "B-001"),
        ("A-001", "validates", "C-001"),
        ("D-001", "mitigates", "A-001"),
        ("E-001", "justifies", "A-001"),
    }


def test_relationship_tables(site):
    """TST-17 (REQ-016, REQ-017, REQ-018): headers, explicit cells and mixed styles."""
    result = site.model("""\
        # Title ^DOC-1

        | ID | Verifies | Satisfied by | Notes |
        |---|---|---|---|
        | ^TC-1 | REQ-1, REQ-2 | | mentions REQ-1 |
        | ^TC-2 | verifies REQ-1 | is satisfied by TC-1 | Depends on TC-1 |
        | ^TC-3 | satisfies REQ-1 | **REQ-1** | REQ-1 is verified by TC-3 |
        | ^TC-4 | REQ-1 and `REQ-2` | REQ-1 unknown | |

        | Item | Verifies |
        |---|---|
        | row | REQ-2 |

        ^REQ-1 One

        ^REQ-2 Two
        """)
    assert result.codes == [
        "7:relationship_conflict",
        "8:invalid_relationship_cell",
        "8:invalid_relationship_cell",
    ]
    typed = {e for e in result.edges if e[1] != "references"}
    assert typed == {
        ("TC-1", "verifies", "REQ-1"),
        ("TC-1", "verifies", "REQ-2"),
        ("TC-2", "verifies", "REQ-1"),
        ("TC-1", "satisfies", "TC-2"),
        ("TC-2", "depends-on", "TC-1"),
        ("REQ-1", "satisfies", "TC-3"),
        ("TC-3", "verifies", "REQ-1"),
        ("DOC-1", "verifies", "REQ-2"),
    }
    assert ("TC-1", "references", "REQ-1") in result.edges


def test_lines_with_declarations(site):
    """TST-14, TST-16 (REQ-015, REQ-016): anchors do not hide a declaration."""
    result = site.model("""\
        # Title

        ## Test ^TC-1

        Verifies REQ-1
        and nothing else.
        REQ-2 is verified by TC-1.
        See also ADR-1.

        - Verifies ADR-1

        ^TC-2 Verifies REQ-1.

        Verifies REQ-2. ^TC-3

        ^REQ-1 x

        ^REQ-2 x

        ^ADR-1 x
        """)
    assert result.warnings == ""
    typed = {e for e in result.edges if e[1] != "references"}
    assert typed == {
        ("TC-1", "verifies", "REQ-1"),
        ("TC-1", "verifies", "REQ-2"),
        ("TC-1", "see", "ADR-1"),
        ("TC-1", "verifies", "ADR-1"),
        ("TC-2", "verifies", "REQ-1"),
        ("TC-3", "verifies", "REQ-2"),
    }


def compile_pdf(directory, name):
    subprocess.run(
        [
            "latexmk",
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"{name}.tex",
        ],
        cwd=directory,
        check=True,
        capture_output=True,
    )
    return directory / f"{name}.pdf"


@pytest.mark.pdf
def test_pdf(book, require_pdf):
    """TST-19 (REQ-022, REQ-024): links of a compiled PDF reach the right places."""
    from pypdf import PdfReader

    result = book.build("latex")
    reader = PdfReader(compile_pdf(result.out, "fixture"))
    aux = (result.out / "fixture.aux").read_text(encoding="utf-8")
    labels = dict(
        re.findall(
            r"\\newlabel\{(\w+:[^}]*)\}\{\{.*?\}\{\d+\}\{.*?\}\{([^{}]+)\}\{\}\}", aux
        )
    )
    for name in (
        "reqs:REQ-001",
        "reqs:req-001",
        "reqs:REQ-002",
        "reqs:REQ:003",
        "reqs:TAB-001",
        "reqs:FIG-001",
        "reqs:LI-001",
        "tests:TC-001",
        "tests:LST-001",
        "tests:Q-001",
    ):
        assert labels[name] in reader.named_destinations, name
    assert labels["reqs:REQ-001"] != labels["reqs:req-001"]
    used = {
        a.get_object()["/A"].get("/D")
        for page in reader.pages
        for a in page.get("/Annots") or []
        if "/A" in a.get_object()
    }
    assert {
        labels["reqs:REQ-001"],
        labels["reqs:req-001"],
        labels["reqs:FIG-001"],
    } <= used
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "[REQ-001]" in text and "[req-001]" in text

    def titles(items):
        for item in items:
            if isinstance(item, list):
                yield from titles(item)
            else:
                yield item.title

    assert "Login [REQ-001]" in list(titles(reader.outline))
    log = (result.out / "fixture.log").read_text(encoding="utf-8", errors="replace")
    assert "Token not allowed in a PDF string" not in log
    assert "undefined references" not in log


@pytest.mark.parametrize(
    ("authored", "translated", "codes"),
    [
        ("Text[^1] ^REQ-001", "Satz[^1] ^REQ-001", []),
        ("Text[^1] ^REQ-001", "Satz[^1]^REQ-001", ["translation_identifier"] * 2),
        ("Text[^1]^REQ-001", "Satz[^1]^REQ-001", ["misplaced_anchor"]),
    ],
)
def test_translated_anchor_after_footnote(site, authored, translated, codes):
    """TST-07, TST-39 (REQ-023, REQ-051): translations do not hide a lost definition."""
    from babel.messages import Catalog, mofile

    site.index(f"# Title\n\n{authored}\n\n[^1]: Note.\n")
    site.conf('language = "de"\nlocale_dirs = ["_locales"]\n')
    catalog = Catalog(locale="de")
    catalog.add(authored, translated)
    with site.put("_locales/de/LC_MESSAGES/index.mo").open("wb") as stream:
        mofile.write_mo(stream, catalog)
    result = site.build()
    assert [c.partition(":")[2] for c in result.codes] == codes
    lost = '<span class="tracey-invalid">^REQ-001</span>' in result.body()
    assert lost is ("]^" in translated)


def test_translation_identifier_diagnostics(site):
    """TST-39 (REQ-051): translation defects do not become semantic facts."""
    from babel.messages import Catalog, mofile, pofile

    from sphinx_tracey.tif import load, semantic_projection

    site.index(
        "# Translation audit ^DOC-001\n\n^REQ-001 See TC-001.\n\n^TC-001 Verifies REQ-001.\n"
    )
    site.conf('language = "en"\nlocale_dirs = ["_locales"]\n')
    original = semantic_projection(
        load(site.model(strict=True).out / "index.tracey.json")
    )
    catalog = Catalog(locale="de")
    catalog.add("Translation audit ^DOC-001", "Übersetzungsprüfung ^DOC-001")
    catalog.add("^REQ-001 See TC-001.", "^req-001 Siehe ^NEW-000.")
    po = site.put("_locales/de/LC_MESSAGES/index.po")
    with po.open("wb") as stream:
        pofile.write_po(stream, catalog)
    with po.with_suffix(".mo").open("wb") as stream:
        mofile.write_mo(stream, catalog)
    result = site.build(overrides={"language": "de"})
    assert "tracey.translation_identifier" in result.warnings
    for spelling in ("REQ-001", "req-001", "TC-001", "NEW-000"):
        assert spelling in result.warnings
    localized = site.model(overrides={"language": "de"})
    assert semantic_projection(load(localized.out / "index.tracey.json")) == original


@pytest.mark.pdf
def test_localized_compiled_pdf(site, require_pdf):
    """TST-39: actual localized PDF contains translated text and native internal links."""
    from babel.messages import Catalog, mofile, pofile
    from pypdf import PdfReader

    site.index(
        "# Translation book ^DOC-001\n\n## Requirement ^REQ-001\n\n"
        "Logs events.\n\n## Test ^TC-001\n\nVerifies REQ-001.\n\n"
        "```{tracey-index}\n:columns: id,incoming,outgoing\n```\n"
    )
    site.conf('language = "en"\nlocale_dirs = ["_locales"]\n')
    catalog = Catalog(locale="fr")
    catalog.add("Requirement ^REQ-001", "Exigence ^REQ-001")
    catalog.add("Verifies REQ-001.", "Vérifie REQ-001.")
    po = site.put("_locales/fr/LC_MESSAGES/index.po")
    with po.open("wb") as stream:
        pofile.write_po(stream, catalog)
    with po.with_suffix(".mo").open("wb") as stream:
        mofile.write_mo(stream, catalog)
    result = site.build("latex", overrides={"language": "fr"}, strict=True)
    assert result.statuscode == 0, result.warnings
    tex = next(result.out.glob("*.tex"))
    reader = PdfReader(compile_pdf(result.out, tex.stem))
    assert "Exigence" in "".join(page.extract_text() for page in reader.pages)
    aux = tex.with_suffix(".aux").read_text(encoding="utf-8")
    labels = dict(
        re.findall(
            r"\\newlabel\{(\w+:[^}]*)\}\{\{.*?\}\{\d+\}\{.*?\}\{([^{}]+)\}\{\}\}", aux
        )
    )
    destinations = {labels["index:REQ-001"], labels["index:TC-001"]}
    assert destinations <= set(reader.named_destinations)
    links = {
        a.get_object()["/A"].get("/D")
        for page in reader.pages
        for a in page.get("/Annots") or []
        if "/A" in a.get_object()
    }
    assert destinations <= links


def test_localized_catalog_refresh_and_parallel(site):
    """TST-39: catalog refresh and parallel reads preserve authoritative graph."""
    from babel.messages import Catalog, mofile, pofile

    from sphinx_tracey.tif import load, semantic_projection

    site.index("# Localized matrix\n\n```{toctree}\nreq\ntest\n```\n")
    site.put("req.md", "# Requirements\n\n^REQ-001 Logs.\n\n^REQ-002 Stores.\n")
    site.put(
        "test.md",
        "# Tests\n\n^TC-001 Verifies REQ-001.\n\n"
        "| ID | Verifies |\n| --- | --- |\n| TC-001 | REQ-002 |\n",
    )
    site.conf('language = "en"\nlocale_dirs = ["_locales"]\ngettext_compact = False\n')
    original = semantic_projection(
        load(site.model(strict=True).out / "index.tracey.json")
    )

    def catalog(message):
        item = Catalog(locale="de")
        item.add("Verifies", "Prüft")
        item.add("^TC-001 Verifies REQ-001.", message)
        item.add("REQ-002", "REQ-002")
        po = site.put("_locales/de/LC_MESSAGES/test.po")
        with po.open("wb") as stream:
            pofile.write_po(stream, item)
        with po.with_suffix(".mo").open("wb") as stream:
            mofile.write_mo(stream, item)

    catalog("Prüft REQ-001. ^TC-001")
    opts = {"overrides": {"language": "de"}, "jobs": 2}
    localized = site.build(strict=True, **opts)
    assert localized.statuscode == 0, localized.warnings
    assert "Prüft" in localized.body("test")
    assert (
        semantic_projection(
            load(site.model(strict=True, **opts).out / "index.tracey.json")
        )
        == original
    )
    catalog("Prüft req-001. ^TC-001")
    changed = site.build(**opts)
    assert "tracey.translation_identifier" in changed.warnings
    site.equals_clean(changed, **opts)
    catalog("Prüft REQ-001. ^TC-001")
    refreshed = site.build(strict=True, **opts)
    assert refreshed.statuscode == 0, refreshed.warnings


def test_mixed_delimiters_can_be_suppressed(site):
    """TST-60 (REQ-076): the advice fails a strict build unless it is suppressed."""
    text = "# Title\n\n^REQ-001 One.\n\n^REQ_002 Two, see REQ-001.\n"
    strict = site.model(text, strict=True)
    assert strict.statuscode == 1
    assert strict.codes == ["5:mixed_delimiters"]
    site.conf('suppress_warnings = ["tracey.mixed_delimiters"]')
    suppressed = site.model(text, strict=True)
    assert suppressed.statuscode == 0, suppressed.warnings
    assert set(suppressed.ids) == {"REQ-001", "REQ_002"}
    assert suppressed.edges == strict.edges == {("REQ_002", "references", "REQ-001")}
