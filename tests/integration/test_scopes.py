"""Recognition and structural scopes in real documents."""

from __future__ import annotations

import re

import pytest


def anchors(result):
    return {
        a["id"]: (a["location"]["line"], a["location"]["column"], a["placement"])
        for a in result.model["items"]
    }


def test_paragraph_boundaries(site):
    """TST-01 (REQ-001, REQ-002, REQ-003): both placements identify the paragraph."""
    result = site.model("""\
        # Title

        ^REQ-001 The system shall authenticate
        the operator, see TC-001.

        The system shall log
        failed attempts, see TC-001. ^REQ-002

        **^REQ-003 Emphasis** is content, `^REQ-009` is code.

        ^TC-001
        A marker on its own line of the paragraph.
        """)
    assert result.warnings == ""
    assert set(result.ids.values()) == {"paragraph"}
    assert anchors(result) == {
        "REQ-001": (3, 1, "leading"),
        "REQ-002": (7, 30, "trailing"),
        "REQ-003": (9, 3, "leading"),
        "TC-001": (11, 1, "leading"),
    }
    assert result.owners == [("TC-001", "REQ-001"), ("TC-001", "REQ-002")]


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("Content ^REQ-001 more content.", "misplaced_anchor"),
        ("Text.\n\n^REQ-001\n\nText.", "stray_identifier"),
        ("^REQ-001\n\n- item", "stray_identifier"),
        ("^REQ- text", "malformed_definition"),
        ("^REQ-001. text", "malformed_definition"),
        ("^REQ--001 text", "malformed_definition"),
        ("^REQ/001 text", "malformed_definition"),
        ("^^REQ-001 text", "malformed_definition"),
        ("^REQ-001ä text", "malformed_definition"),
        ("^123 text", "malformed_definition"),
        ("^2D text", "malformed_definition"),
        ("^2D-REQ-001 text", "malformed_definition"),
        ("^REQ-1000000000000000000 text", "malformed_definition"),
        ("- a\n\n<!-- c -->\n\n% comment\n\n^REQ-001", "ambiguous_scope"),
        ("| A |\n|---|\n| b |\n^REQ-001", "ambiguous_scope"),
        ("| ^REQ-001 | B |\n|---|---|\n| a | b |", "misplaced_anchor"),
        ("| A | B | C |\n|---|---|---|\n| a | ^REQ-001 | c |", "misplaced_anchor"),
        ("| A | B |\n|---|---|\n| a ^REQ-001 | c |", "misplaced_anchor"),
        ("```{rubric} Rubric ^REQ-001\n```", "unsupported_context"),
        ("```{only} html\n^REQ-001 text\n```", "unsupported_context"),
        ("Text[^1]^REQ-001\n\n[^1]: Note.", "misplaced_anchor"),
        ("Text[^1]^REQ-001 more\n\n[^1]: Note.", "misplaced_anchor"),
        ("Text **bold[^1]^REQ-000**\n\n[^1]: Note.", "misplaced_anchor"),
        ("Text[^1]^REQ-001.\n\n[^1]: Note.", "malformed_definition"),
        ("| A |\n|---|\n| b[^1]^REQ-001 |\n\n[^1]: Note.", "misplaced_anchor"),
    ],
)
def test_invalid_anchors(site, text, code):
    """TST-02 (REQ-001, REQ-002, REQ-021): diagnose without recovering anything."""
    result = site.model(f"# Title\n\n{text}\n")
    assert [c.partition(":")[2] for c in result.codes] == [code]
    assert result.model["items"] == result.model["occurrences"] == []
    assert result.model["pending"] == []
    assert site.build(strict=True).statuscode == 1


@pytest.mark.parametrize(
    "text",
    [
        "^REQ-001 text ^REQ-002",
        "^REQ-001 ^REQ-002 text",
        "| A | B |\n|---|---|\n| ^REQ-001 | ^REQ-002 |",
        "- a\n\n  ^REQ-001 inner\n- b\n\n^REQ-002\n\n## Heading ^REQ-003 ^REQ-004",
    ],
)
def test_competing_anchors(site, text):
    """TST-02 (REQ-004): anchors of the same scope are all rejected."""
    result = site.model(f"# Title\n\n{text}\n")
    assert [c.partition(":")[2] for c in result.codes] == ["multiple_definitions"] * 2
    assert set(result.ids) <= {"REQ-001", "REQ-002"}


def test_headings(site):
    """TST-03 (REQ-003, REQ-004, REQ-015): sections include their subsections."""
    result = site.model("""\
        # Title ^DOC-001

        Mentions REQ-001.

        ## Authentication ^REQ-001

        ### Rationale

        See REQ-002.

        | A |
        |---|
        | REQ-002 |

        ## Next topic

        REQ-002 again.

        ^REQ-002 Setext
        ---------------

        Mentions REQ-001.

        ### ^REQ-003 Nested

        Mentions REQ-001.
        """)
    assert result.warnings == ""
    assert result.ids == {
        "DOC-001": "document",
        "REQ-001": "section",
        "REQ-002": "section",
        "REQ-003": "section",
    }
    assert result.parents == {
        "DOC-001": None,
        "REQ-001": "DOC-001",
        "REQ-002": "DOC-001",
        "REQ-003": "REQ-002",
    }
    assert result.owners == [
        ("REQ-001", "DOC-001"),
        ("REQ-002", "REQ-001"),
        ("REQ-002", "REQ-001"),
        ("REQ-002", "DOC-001"),
        ("REQ-001", "REQ-002"),
        ("REQ-001", "REQ-003"),
    ]
    # Containment is no relationship.
    assert ("DOC-001", "references", "REQ-003") not in result.edges


def test_title_of_several_top_level_sections(site):
    """TST-03 (REQ-003): a title identifies the document only if it is unique."""
    result = site.model("# One ^A-1\n\nB-1\n\n# Two ^B-1\n\nA-1\n")
    assert result.ids == {"A-1": "section", "B-1": "section"}
    assert result.owners == [("B-1", "A-1"), ("A-1", "B-1")]


def test_lists(site):
    """TST-04 (REQ-003, REQ-004, REQ-015): items include their descendants."""
    result = site.model("""\
        # Title

        - ^SC-001 Camera subsystem, SC-009
          - ^SC-002 Camera controller, SC-009
          - Image acquisition ^SC-003

            Later paragraph, SC-009.

            ^SC-004 Independent paragraph, SC-009.

        ^SC-009

        1. ^SC-005 Ordered
        2. ^SC-006

        * [ ] ^SC-007 Task
        * [x] Done ^SC-008
        """)
    assert result.warnings == ""
    assert result.ids == {
        "SC-001": "list-item",
        "SC-002": "list-item",
        "SC-003": "list-item",
        "SC-004": "paragraph",
        "SC-005": "list-item",
        "SC-006": "list-item",
        "SC-007": "list-item",
        "SC-008": "list-item",
        "SC-009": "list",
    }
    assert result.parents["SC-001"] == "SC-009"
    assert result.parents["SC-002"] == result.parents["SC-003"] == "SC-001"
    assert result.parents["SC-004"] == "SC-003"
    assert result.owners == [
        ("SC-009", o) for o in ("SC-001", "SC-002", "SC-003", "SC-004")
    ]


def test_tables(site):
    """TST-05 (REQ-002, REQ-003, REQ-004): rows and tables are separate scopes."""
    result = site.model(r"""
        # Title

        | ID       | Requirement          |
        |----------|----------------------|
        | ^REQ-001 | Authentication TAB-1 |
        | ^REQ-002 text | a \| b TAB-1    |

        ^TAB-1

        | Requirement           | ID       |
        |-----------------------|----------|
        | Authorization \| TAB-1 | ^REQ-003 |
        | More                  | text ^REQ-004 |

        | ID |
        |----|
        | ^REQ-005 |
        | text ^REQ-006 |

        ```{table} Caption ^TAB-2
        | A |
        |---|
        | REQ-001 |
        ```

        ```{list-table}
        :header-rows: 1

        * - ID
          - Text
        * - ^REQ-007
          - TAB-1
        ```
        """)
    assert result.warnings == ""
    assert {k for k, v in result.ids.items() if v == "row"} == {
        f"REQ-00{i}" for i in range(1, 8)
    }
    assert result.ids["TAB-1"] == result.ids["TAB-2"] == "table"
    assert result.parents["REQ-001"] == "TAB-1"
    assert result.owners == [
        ("TAB-1", "REQ-001"),
        ("TAB-1", "REQ-002"),
        ("TAB-1", "REQ-003"),
        ("REQ-001", "TAB-2"),
        ("TAB-1", "REQ-007"),
    ]
    positions = anchors(result)
    assert positions["REQ-003"][:2] == (13, 28)
    titles = {a["id"]: a["title"] for a in result.model["items"]}
    assert titles["REQ-001"] == "Authentication TAB-1"


def test_structured_elements(site):
    """TST-06 (REQ-002, REQ-003, REQ-023): every row of the scope table."""
    site.put("dot.png", b"\x89PNG\r\n\x1a\n")
    result = site.model("""\
        # Title

        > ^Q-1 Quote

        > Quote
        >
        > second ^Q-2

        > Quote

        ^Q-3

        ```{note}
        ^P-1 Paragraph in a note
        ```

        ^N-1

        ```{admonition} Title ^N-2
        Text
        ```

        :::box
        First

        ^P-3 second
        :::

        ^C-1

        Term ^T-1
        : Definition
        : ^P-4 second

        ```{figure} dot.png
        Caption ^F-1

        ^P-5 Legend
        ```

        ```{figure} dot.png
        ```

        ^F-2

        ```{image} dot.png
        ```

        ^F-3

        ```{code-block} python
        :caption: Listing ^L-1

        x = "^X-1 F-1"
        ```

        ```python
        ^X-2 = F-1
        ```

        ^L-2

            ^X-3 indented F-1

        ^L-3

        $$
        a^2
        $$

        ^E-1

        Note [^a].

        [^a]: ^FN-1 Footnote
        """)
    kinds = {
        "Q": "blockquote",
        "N": "admonition",
        "P": "paragraph",
        "C": "container",
        "T": "definition",
        "F": "figure",
        "L": "listing",
        "E": "equation",
        "FN": "footnote",
    }
    assert result.ids.keys() == {
        "Q-1",
        "Q-2",
        "Q-3",
        "P-1",
        "N-1",
        "N-2",
        "P-3",
        "C-1",
        "T-1",
        "P-4",
        "F-1",
        "P-5",
        "F-2",
        "F-3",
        "L-1",
        "L-2",
        "L-3",
        "E-1",
        "FN-1",
    }
    assert result.ids == {k: kinds[k.partition("-")[0]] for k in result.ids}
    assert result.model["occurrences"] == []
    assert result.warnings == ""


PROTECTED = r"""
---
title: ^REQ-011 REQ-001
---

# Title

^REQ-001 Target

(req-label)=
Escaped \^REQ-012 and \^REQ-001 and REQ\-001 and &#94;REQ-001.

Code `^REQ-013 REQ-001` and math $^REQ-014$ and $x^2 REQ-001$ and x^REQ-015 and 2^10.

[link REQ-001](https://example.org/REQ-001) ![image ^REQ-016 REQ-001](x.png) <https://example.org/REQ-001>

https://example.org/REQ-001?id=REQ-001 docs/REQ-001 docs\\REQ-001 REQ-001.md x@REQ-001 #REQ-001

<b title="REQ-001">x</b> <a href="x">REQ-001</a> <!-- ^REQ-017 REQ-001 -->

~~^REQ-018 REQ-001~~ {ref}`REQ-001 <req-label>` {abbr}`REQ-001 (REQ-001)`

[[requirements#^REQ-019]] ![[requirements#^REQ-001]] [[REQ-001]]

% ^REQ-020 comment REQ-001

<div>
^REQ-021 REQ-001
</div>

{{ ref }} {{ bold }}

Prefix-REQ-001 REQ-001abc REQ-001-x REQ-0011 1.2.3 UTF-8

```
^REQ-022 REQ-001
```

Footnotes [^REQ-001] and [^REQ-023].

[^REQ-001]: The label is the name of an item.
[^REQ-023]: The label only looks like a definition.
""".lstrip()


def test_protected_contexts(site):
    """TST-07 (REQ-002, REQ-023, REQ-024, REQ-036): native syntax stays untouched."""
    site.conf("""
        myst_substitutions = {"ref": "REQ-001", "bold": "**REQ-001**"}
        suppress_warnings += ["image.not_readable"]
        """)
    result = site.model(PROTECTED)
    assert list(result.ids) == ["REQ-001"]
    assert [o["target"] for o in result.model["occurrences"]] == ["REQ-0011"]
    assert result.codes == ["32:undefined_reference"]
    body = site.build().body()
    assert "Escaped ^REQ-012 and ^REQ-001 and REQ-001 and ^REQ-001." in body
    assert body.count('href="#REQ-001"') == 0
    assert "[[requirements#^REQ-019]]" in body
    assert body.count('role="doc-noteref"') == body.count('role="doc-footnote"') == 2


@pytest.mark.parametrize("identifier", ["REQ-001", "req-001", "login"])
def test_footnote_label_equals_identifier(site, identifier):
    """TST-07 (REQ-002, REQ-023): a footnote and an item can share their name."""
    text = f"""\
        # Title

        ^{identifier} Item [^{identifier}].

        ^TC-001 Test of {identifier}.

        [^{identifier}]: Note.
        """
    result = site.model(text)
    assert result.warnings == ""
    assert result.ids == {identifier: "paragraph", "TC-001": "paragraph"}
    assert result.edges == {("TC-001", "references", identifier)}
    html = site.build(strict=True)
    assert html.statuscode == 0
    body = html.body()
    ids = re.findall(r'\bid="([^"]+)"', body)
    assert len(ids) == len(set(ids))
    note = re.search(r'<aside class="footnote brackets" id="([^"]+)"', body)[1]
    marker = re.search(r'class="footnote-reference brackets" href="#([^"]+)"', body)[1]
    item = re.search(r'class="reference internal" href="#([^"]+)"', body)[1]
    assert marker == note != item
    assert item in ids


@pytest.mark.parametrize("text", ["Text [^REQ-001].", "[^REQ-001] text."])
def test_undefined_footnote_is_no_definition(site, text):
    """TST-07 (REQ-002, REQ-023): the native error is the only diagnostic."""
    result = site.model(f"# Title\n\n{text}\n")
    assert result.model["items"] == result.model["occurrences"] == []
    assert "Unknown target name" in result.warnings
    assert "[tracey." not in result.warnings


def test_anchors_beside_footnotes(site):
    """TST-01, TST-07 (REQ-001, REQ-023): a space separates both syntaxes."""
    result = site.model("""\
        # Title

        ^REQ-001 Leading[^1]

        Trailing[^1] ^REQ-002

        ^REQ-003[^1] Adjacent

        Escaped[^1]\\^REQ-004 and exponent[^1]^2

        [^1]: Note.
        """)
    assert result.warnings == ""
    assert anchors(result) == {
        "REQ-001": (3, 1, "leading"),
        "REQ-002": (5, 14, "trailing"),
        "REQ-003": (7, 1, "leading"),
    }


def test_anchor_after_footnote_explains_the_space(site):
    """TST-07 (REQ-002, REQ-021): a lost definition is never silent."""
    result = site.model("# Title\n\nText[^1]^REQ-001\n\n[^1]: Note.\n")
    assert "3:9: WARNING: ^REQ-001 directly follows a footnote" in result.warnings
    assert "put a space before the caret" in result.warnings
    body = site.build().body()
    assert '<span class="tracey-invalid">^REQ-001</span>' in body


def test_eligible_contexts(site):
    """TST-01, TST-07 (REQ-002): punctuation and emphasis do not hide references."""
    result = site.model("""\
        # Title

        ^REQ-001 Target

        REQ-001. (REQ-001), "REQ-001": **REQ-001** *REQ-001* [REQ-001] REQ-001/REQ-001
        REQ-001's REQ-001-- <b>REQ-001</b> \\(REQ-001\\) REQ-001!
        """)
    found = [o["location"]["column"] for o in result.model["occurrences"]]
    assert found == [1, 11, 22, 34, 45, 55, 64, 72, 1, 11, 24, 38, 48]


def test_generated_and_repeated_definitions(site):
    """TST-27 (REQ-036): substitutions and repeated includes are rejected."""
    site.conf('myst_substitutions = {"id": "^REQ-002 x"}')
    site.put("part.inc", "^REQ-001 Included, see TC-001.\n")
    include = "```{include} part.inc\n```\n"
    result = site.model(f"# Title\n\n{include}\n{{{{ id }}}}\n\n^TC-001 Test REQ-001\n")
    assert result.codes == ["6:unsupported_context"]
    assert result.model["items"][0]["location"] == {
        "path": "part.inc",
        "line": 1,
        "column": 1,
    }
    assert result.edges == {
        ("REQ-001", "references", "TC-001"),
        ("TC-001", "references", "REQ-001"),
    }
    result = site.model(f"# Title\n\n{include}\n{include}\n^TC-001 Test REQ-001\n")
    assert result.codes == ["1:repeated_definition"]
    assert {o["target"]: o["status"] for o in result.model["occurrences"]} == {
        "REQ-001": "ambiguous",
        "TC-001": "resolved",
    }


def test_included_sources(site):
    """TST-12, TST-27 (REQ-013, REQ-036): positions refer to the physical file."""
    site.put(
        "parts/a.inc",
        "intro\n<!-- start -->\n\n- x\n  - ^REQ-001 nested\n\nend ^REQ-002\n",
    )
    result = site.model(
        "# Title\n\n````{note}\n```{include} parts/a.inc\n:start-after: <!-- start -->\n"
        "```\n````\n"
    )
    assert {a["id"]: tuple(a["location"].values()) for a in result.model["items"]} == {
        "REQ-001": ("parts/a.inc", 5, 5),
        "REQ-002": ("parts/a.inc", 7, 5),
    }


def test_restructuredtext_is_native(site):
    """TST-07 (REQ-023): embedded reStructuredText is eligible, standalone rST stays native."""
    site.put("page.rst", "Page\n====\n\n^REQ-002 text REQ-001\n")
    result = site.model("""\
        # Title

        ```{toctree}
        page
        ```

        ```{eval-rst}
        ^REQ-003 text REQ-001
        ```

        ^REQ-001 text
        """)
    assert set(result.ids) == {"REQ-001", "REQ-003"}
    assert result.owners == [("REQ-001", "REQ-003")]


def test_digit_leading_tokens_do_not_recover_a_known_suffix(site):
    """TST-02, TST-08 (REQ-002, REQ-007): malformed candidates are consumed whole."""
    result = site.model(
        "# T\n\n^REQ-001 Existing\n\n^2D-REQ-001 Invalid\n\nSee 2D-REQ-001.\n"
    )
    assert set(result.ids) == {"REQ-001"}
    assert result.model["occurrences"] == []
    assert result.model["pending"] == []
    assert [code.partition(":")[2] for code in result.codes] == ["malformed_definition"]
