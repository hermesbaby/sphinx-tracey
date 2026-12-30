"""Structural membership and reference ownership are independent test oracles."""

from __future__ import annotations

import json
import re
from pathlib import Path
from textwrap import dedent

import pytest

# Observe the actual selected native subtree, before navigation targets replace
# its temporary annotations. Do not recalculate scope using parser rules.
PROBE = """
import json
import re
from pathlib import Path
from docutils import nodes
from sphinx.transforms import SphinxTransform
from sphinx_tracey.collector import DESTINATIONS

class ScopeProbe(SphinxTransform):
    default_priority = 16

    def apply(self, **kwargs):
        if self.env.docname != "index":
            return
        data = self.env.get_domain("tracey").documents[self.env.docname]
        observed = {
            data.definitions[index].id: re.findall(r"REF-10[1-8]", node.astext())
            for node in self.document.findall(nodes.Element)
            for index in node.get(DESTINATIONS, ())
        }
        Path(PROBE_PATH).write_text(json.dumps(observed), encoding="utf-8")

def setup(app):
    app.add_transform(ScopeProbe)
"""


def refs(numbers):
    return [f"REF-10{n}" for n in numbers]


def configure(site, extra=""):
    site.conf(
        'extensions += ["sphinx_design"]\n'
        + f"PROBE_PATH = {str(site.base / 'scope-probe.json')!r}\n"
        + PROBE
        + extra
    )
    site.put(
        "targets.md",
        "---\norphan: true\n---\n\n# Target definitions\n\n"
        + "\n\n".join(f"^{ref} Target." for ref in refs(range(1, 9)))
        + "\n",
    )
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>',
    )


def observed(site, source, extra=""):
    configure(site, extra)
    result = site.model(source, strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.warnings == ""
    membership = json.loads(
        (site.base / "scope-probe.json").read_text(encoding="utf-8")
    )
    return result, membership


# The surrounding paragraphs (1 and 8) never belong to SC-001.
# Distinct witnesses in each structural child detect incorrect starts, ends,
# ancestor selection and sibling capture, including protected literal content.
@pytest.mark.parametrize(
    ("body", "kind", "members", "owned"),
    [
        pytest.param(
            "^SC-001 First REF-102\nlast REF-103.",
            "paragraph",
            [2, 3],
            [2, 3],
            id="paragraph-leading",
        ),
        pytest.param(
            "First REF-102  \nlast REF-103. ^SC-001",
            "paragraph",
            [2, 3],
            [2, 3],
            id="paragraph-trailing-hard-break",
        ),
        pytest.param(
            "^SC-001 First REF-102 and last REF-103.",
            "paragraph",
            [2, 3],
            [2, 3],
            id="paragraph-rewrapped",
        ),
        pytest.param(
            "^SC-001\nFirst REF-102 and last REF-103.",
            "paragraph",
            [2, 3],
            [2, 3],
            id="paragraph-marker-line",
        ),
        pytest.param(
            "## ^SC-001 Heading REF-102\n\nBody REF-103.\n\n### Child REF-104\n\nBody REF-105.\n\n## Next",
            "section",
            [2, 3, 4, 5],
            [2, 3, 4, 5],
            id="atx",
        ),
        pytest.param(
            "Heading REF-102 ^SC-001\n-----------------------\n\nBody REF-103.\n\n### Child REF-104\n\nBody REF-105.\n\n## Next",
            "section",
            [2, 3, 4, 5],
            [2, 3, 4, 5],
            id="setext",
        ),
        pytest.param(
            "- ^SC-001 First REF-102\n  - Child REF-103\n\n  Later REF-104.\n- Sibling REF-105",
            "list-item",
            [2, 3, 4],
            [2, 3, 4],
            id="nested-list-item",
        ),
        pytest.param(
            "1. First REF-102 ^SC-001\n\n   Later REF-103.\n2. Sibling REF-104",
            "list-item",
            [2, 3],
            [2, 3],
            id="ordered-item-trailing",
        ),
        pytest.param(
            "- [ ] ^SC-001 First REF-102\n- [x] Sibling REF-103",
            "list-item",
            [2],
            [2],
            id="task-item",
        ),
        pytest.param(
            "- First REF-102\n  - Child REF-103\n- Last REF-104\n\n^SC-001",
            "list",
            [2, 3, 4],
            [2, 3, 4],
            id="whole-list",
        ),
        pytest.param(
            "| REF-102 | Header |\n|---|---|\n| ^SC-001 REF-103 | REF-104 |\n| REF-105 | REF-106 |",
            "row",
            [3, 4],
            [3, 4],
            id="row-first-cell",
        ),
        pytest.param(
            "| REF-102 | Header |\n|---|---|\n| REF-103 | REF-104 ^SC-001 |\n| REF-105 | REF-106 |",
            "row",
            [3, 4],
            [3, 4],
            id="row-last-cell",
        ),
        pytest.param(
            "| REF-102 |\n|---|\n| REF-103 ^SC-001 |\n| REF-104 |",
            "row",
            [3],
            [3],
            id="row-one-cell",
        ),
        pytest.param(
            "| REF-102 | Header |\n|---|---|\n| REF-103 | REF-104 |\n\n^SC-001",
            "table",
            [2, 3, 4],
            [2, 3, 4],
            id="whole-table",
        ),
        pytest.param(
            ":::{table} ^SC-001 Caption REF-102\n\n| REF-103 |\n|---|\n| REF-104 |\n:::",
            "table",
            [2, 3, 4],
            [2, 3, 4],
            id="table-caption",
        ),
        pytest.param(
            ":::{list-table}\n:header-rows: 1\n\n* - REF-102\n  - Header\n* - ^SC-001 REF-103\n  - REF-104\n\n    REF-105\n* - REF-106\n  - Sibling\n:::",
            "row",
            [3, 4, 5],
            [3, 4, 5],
            id="multiline-list-table",
        ),
        pytest.param(
            ':::{csv-table}\n:header-rows: 1\n\n"REF-102", "Header"\n"REF-103", "REF-104 ^SC-001"\n"REF-105", "Sibling"\n:::',
            "row",
            [3, 4],
            [3, 4],
            id="inline-csv",
        ),
        pytest.param(
            "> ^SC-001 First REF-102\n>\n> Last REF-103",
            "blockquote",
            [2, 3],
            [2, 3],
            id="quote-leading",
        ),
        pytest.param(
            "> First REF-102\n>\n> Last REF-103 ^SC-001",
            "blockquote",
            [2, 3],
            [2, 3],
            id="quote-trailing",
        ),
        pytest.param(
            "> First REF-102\n>\n> Last REF-103\n\n^SC-001",
            "blockquote",
            [2, 3],
            [2, 3],
            id="quote-detached",
        ),
        pytest.param(
            ":::{admonition} ^SC-001 Title REF-102\nFirst REF-103.\n\nLast REF-104.\n:::",
            "admonition",
            [2, 3, 4],
            [2, 3, 4],
            id="admonition-title",
        ),
        pytest.param(
            ":::{note}\nFirst REF-102.\n\nLast REF-103.\n:::\n\n^SC-001",
            "admonition",
            [2, 3],
            [2, 3],
            id="admonition-detached",
        ),
        pytest.param(
            ":::box\nFirst REF-102.\n\nLast REF-103.\n:::\n\n^SC-001",
            "container",
            [2, 3],
            [2, 3],
            id="div-detached",
        ),
        pytest.param(
            ":::box\nFirst REF-102.\n\n^SC-001 Middle REF-103.\n\nLast REF-104.\n:::",
            "paragraph",
            [3],
            [3],
            id="paragraph-in-container",
        ),
        pytest.param(
            "Term REF-102 ^SC-001\n: First REF-103.\n: Last REF-104.\n\nNext term REF-105\n: REF-106.",
            "definition",
            [2, 3, 4],
            [2, 3, 4],
            id="definition-list",
        ),
        pytest.param(
            ":::{glossary}\n^SC-001 Term REF-102\nAlternative REF-103\n    First REF-104.\n\n    Last REF-105.\n\nOther REF-106\n    Sibling.\n:::",
            "definition",
            [2, 3, 4, 5],
            [2, 3, 4, 5],
            id="glossary-alternatives",
        ),
        pytest.param(
            "Footnote [^a].\n\n[^a]: ^SC-001 First REF-102.\n\n    Last REF-103.",
            "footnote",
            [2, 3],
            [2, 3],
            id="footnote",
        ),
        pytest.param(
            ":::{figure} asset.svg\nCaption REF-102 ^SC-001\n\nLegend REF-103.\n:::",
            "figure",
            [2, 3],
            [2, 3],
            id="figure-caption",
        ),
        pytest.param(
            ":::{figure} asset.svg\nCaption REF-102\n\nLegend REF-103.\n:::\n\n^SC-001",
            "figure",
            [2, 3],
            [2, 3],
            id="figure-detached",
        ),
        pytest.param(
            "```{image} asset.svg\n:alt: REF-102\n```\n\n^SC-001",
            "figure",
            [2],
            [],
            id="image-detached",
        ),
        pytest.param(
            ":::{code-block} text\n:caption: ^SC-001 Caption REF-102\n\nREF-103\nREF-104\n:::",
            "listing",
            [2, 3, 4],
            [2],
            id="listing-caption",
        ),
        pytest.param(
            "```text\nREF-102\nREF-103\n```\n\n^SC-001",
            "listing",
            [2, 3],
            [],
            id="fenced-listing",
        ),
        pytest.param(
            "    REF-102\n    REF-103\n\n^SC-001",
            "listing",
            [2, 3],
            [],
            id="indented-listing",
        ),
        pytest.param(
            "$$\nREF-102 + REF-103\n$$\n\n^SC-001",
            "equation",
            [2, 3],
            [],
            id="equation",
        ),
        pytest.param(
            ":::{card} ^SC-001 Card REF-102\nFirst REF-103.\n\nLast REF-104.\n:::",
            "card",
            [2, 3, 4],
            [2, 3, 4],
            id="card-title",
        ),
        pytest.param(
            ":::{dropdown} Drop REF-102 ^SC-001\nFirst REF-103.\n\nLast REF-104.\n:::",
            "dropdown",
            [2, 3, 4],
            [2, 3, 4],
            id="dropdown-title",
        ),
        pytest.param(
            "::::{tab-set}\n:::{tab-item} ^SC-001 Tab REF-102\nREF-103\n:::\n:::{tab-item} Other REF-104\nREF-105\n:::\n::::",
            "tab-item",
            [2, 3],
            [2, 3],
            id="tab-item",
        ),
        pytest.param(
            "::::{grid} 2\n:::{grid-item}\nREF-102\n:::\n:::{grid-item}\nREF-103\n:::\n::::\n\n^SC-001",
            "grid",
            [2, 3],
            [2, 3],
            id="grid-detached",
        ),
        pytest.param(
            "```{hlist}\n:columns: 2\n\n- ^SC-001 REF-102\n- REF-103\n```",
            "list-item",
            [2],
            [2],
            id="hlist-item",
        ),
        pytest.param(
            "::::{tab-set}\n:::{tab-item} First REF-102\nREF-103\n:::\n:::{tab-item} Second REF-104\nREF-105\n:::\n::::\n\n^SC-001",
            "tab-set",
            [2, 3, 4, 5],
            [2, 3, 4, 5],
            id="tab-set-detached",
        ),
        pytest.param(
            "```{note}\nFirst REF-102.\n\nLast REF-103.\n```\n\n^SC-001",
            "admonition",
            [2, 3],
            [2, 3],
            id="admonition-backtick",
        ),
        pytest.param(
            "```{eval-rst}\n+----------------------+---------+\n| Header REF-102       | Header  |\n+======================+=========+\n| ^SC-001 REF-103      | REF-104 |\n+----------------------+---------+\n| REF-105              | REF-106 |\n+----------------------+---------+\n```",
            "row",
            [3, 4],
            [3, 4],
            id="rst-grid-table",
        ),
        pytest.param(
            ":::{eval-rst}\n^SC-001 First REF-102\nlast REF-103.\n\nOther REF-104.\n:::",
            "paragraph",
            [2, 3],
            [2, 3],
            id="rst-paragraph",
        ),
        pytest.param(
            ":::{eval-rst}\n* ^SC-001 First REF-102\n\n  Last REF-103.\n* Other REF-104.\n:::",
            "list-item",
            [2, 3],
            [2, 3],
            id="rst-list",
        ),
    ],
)
def test_scope_content(site, body, kind, members, owned):
    """TST-01, TST-03, TST-04, TST-05, TST-06, TST-07, TST-32, TST-33 (REQ-003, REQ-015): exact witness membership and ownership."""
    chapter_dir = (
        Path(__file__).parents[2] / "docs" / "02-user-documentation/04-reference"
    )
    catalog = "\n".join(
        chapter.read_text(encoding="utf-8")
        for chapter in sorted(chapter_dir.glob("[0-9][0-9]-*.md"))
    )
    assert f"~~~markdown\n{body}\n~~~" in catalog, (
        "scope fixture missing from user reference"
    )

    def fmt(numbers):
        return ", ".join(f"`{r}`" for r in refs(numbers)) or "none"

    assert (
        f"Expected scope: `{kind}`. Scope contains {fmt(members)}; owned references: {fmt(owned)}."
        in catalog
    )
    result, membership = observed(
        site, f"# Title\n\nBefore REF-101.\n\n{body}\n\nAfter REF-108.\n"
    )
    assert result.ids["SC-001"] == kind
    assert result.parents["SC-001"] is None
    assert membership == {"SC-001": refs(members)}
    # All unprotected witnesses, including siblings, must survive once.
    protected = set(refs(members)) - set(refs(owned))
    eligible = set(re.findall(r"REF-10[1-8]", body)) | set(refs([1, 8]))
    expected = {
        ref: "SC-001" if ref in refs(owned) else None for ref in eligible - protected
    }
    assert len(result.owners) == len(expected)
    assert dict(result.owners) == expected
    assert set(result.ids) == {"SC-001", *refs(range(1, 9))}

    # Independently enumerate the original physical scope's witnesses.
    trace_item = next(a for a in result.model["items"] if a["id"] == "SC-001")
    assert trace_item["scope"]["status"] == "exact", trace_item["scope"]
    raw_scope = b"".join(
        site.read(f["path"])[
            f["region"]["byteOffset"] : f["region"]["byteOffset"]
            + f["region"]["byteLength"]
        ]
        for f in trace_item["scope"]["fragments"]
    )
    assert re.findall(rb"REF-10[1-8]", raw_scope) == [r.encode() for r in refs(members)]
    for o in result.model["occurrences"]:
        if o["target"] not in expected:
            continue
        physical = o["sourceRange"]
        assert physical is not None, o
        r = physical["region"]
        assert (
            site.read(physical["path"])[
                r["byteOffset"] : r["byteOffset"] + r["byteLength"]
            ]
            == o["target"].encode()
        )


def test_nested_membership(site):
    """TST-03, TST-04, TST-14 (REQ-003, REQ-004, REQ-015): exact inclusive membership and exclusive ownership."""
    result, membership = observed(
        site,
        dedent("""\
        # ^SC-001 Title REF-101

        ## ^SC-002 Section REF-102

        - ^SC-003 List REF-103
          - ^SC-004 Child REF-104

          Later REF-105.

        ^SC-005 Paragraph REF-106.

        ## Sibling REF-107

        End REF-108.
        """),
    )
    assert membership == {
        "SC-001": refs(range(1, 9)),
        "SC-002": refs(range(2, 7)),
        "SC-003": refs([3, 4, 5]),
        "SC-004": refs([4]),
        "SC-005": refs([6]),
    }
    assert {
        key: value for key, value in result.parents.items() if key.startswith("SC-")
    } == {
        "SC-001": None,
        "SC-002": "SC-001",
        "SC-003": "SC-002",
        "SC-004": "SC-003",
        "SC-005": "SC-002",
    }
    assert result.owners == list(
        zip(
            refs(range(1, 9)),
            [
                "SC-001",
                "SC-002",
                "SC-003",
                "SC-004",
                "SC-003",
                "SC-005",
                "SC-001",
                "SC-001",
            ],
            strict=True,
        )
    )


@pytest.mark.parametrize("fence", ["```", ":::"])
def test_external_csv_membership(site, fence):
    """TST-05, TST-33 (REQ-003, REQ-015, REQ-043): whole multiline row, not neighboring rows."""
    site.put(
        "rows.csv",
        'REF-102,Header\n"^SC-001 REF-103","REF-104\nREF-105"\nREF-106,Other\n',
    )
    result, membership = observed(
        site,
        f"# Title\n\nREF-101.\n\n{fence}{{csv-table}}\n:file: rows.csv\n:header-rows: 1\n{fence}\n\nREF-108.\n",
    )
    assert result.ids["SC-001"] == "row"
    assert membership == {"SC-001": refs([3, 4, 5])}
    # Occurrences are sorted by physical resource, not visual row order.
    expected = {
        ref: "SC-001" if ref in refs([3, 4, 5]) else None
        for ref in refs([1, 2, 3, 4, 5, 6, 8])
    }
    assert len(result.owners) == len(expected)
    assert dict(result.owners) == expected


def test_nested_design_membership(site):
    """TST-06, TST-14, TST-32 (REQ-003, REQ-004, REQ-015, REQ-044): nested Design scopes."""
    result, membership = observed(
        site,
        dedent("""\
        # Title

        REF-101.

        :::::{grid} 2
        ::::{grid-item-card} ^SC-002 Card REF-102
        REF-103

        :::{dropdown} ^SC-003 Drop REF-104
        REF-105
        :::

        REF-106
        ::::
        ::::{grid-item}
        REF-107
        ::::
        :::::

        ^SC-001

        REF-108.
        """),
    )
    assert membership == {
        "SC-001": refs(range(2, 8)),
        "SC-002": refs(range(2, 7)),
        "SC-003": refs([4, 5]),
    }
    assert {
        key: value for key, value in result.parents.items() if key.startswith("SC-")
    } == {
        "SC-001": None,
        "SC-002": "SC-001",
        "SC-003": "SC-002",
    }
    assert result.owners == list(
        zip(
            refs(range(1, 9)),
            [None, "SC-002", "SC-002", "SC-003", "SC-003", "SC-002", "SC-001", None],
            strict=True,
        )
    )


@pytest.mark.parametrize(
    ("body", "diagnostic", "count"),
    [
        ("^SC-001 First REF-102 ^SC-002", "multiple_definitions", 2),
        ("^SC-001\n\nNext REF-102.", "stray_identifier", 1),
        ("Earlier REF-102.\n\n^SC-001", "stray_identifier", 1),
        ("Heading REF-102\n---------------\n\n^SC-001", "stray_identifier", 1),
        ("> Outside REF-102.\n\n:::box\n^SC-001\n:::", "stray_identifier", 1),
        ("> Inside REF-102.\n>\n> ^SC-001\n\nAfter", "stray_identifier", 1),
        (
            "| Header | Header |\n|---|---|\n| ^SC-001 REF-102 | REF-103 ^SC-002 |",
            "multiple_definitions",
            2,
        ),
        (
            "| Head | Head | Head |\n|---|---|---|\n| REF-102 | ^SC-001 | REF-103 |",
            "misplaced_anchor",
            1,
        ),
    ],
)
def test_invalid_scope_membership(site, body, diagnostic, count):
    """TST-02, TST-06 (REQ-004, REQ-021): no scope or recovered anchor for invalid associations."""
    configure(site)
    result = site.model(f"# Title\n\n{body}\n", strict=True)
    assert result.statuscode != 0
    assert [code.partition(":")[2] for code in result.codes] == [diagnostic] * count
    assert set(result.ids) == set(refs(range(1, 9)))
    assert not json.loads((site.base / "scope-probe.json").read_text(encoding="utf-8"))
    assert not any(
        owner is not None or target.startswith("SC-") for target, owner in result.owners
    )
    assert result.edges == set()


def test_included_membership(site):
    """TST-03, TST-14, TST-27 (REQ-003, REQ-015, REQ-036): logical scope spans physical sources."""
    site.put("part.inc", "First REF-103.\n\n^SC-002 Nested REF-104.\n\nLast REF-105.\n")
    result, membership = observed(
        site,
        dedent("""\
        # Title

        REF-101.

        ## ^SC-001 Section REF-102

        ```{include} part.inc
        ```

        After include REF-106.

        ## Sibling REF-107

        End REF-108.
        """),
    )
    assert membership == {"SC-001": refs(range(2, 7)), "SC-002": refs([4])}
    assert result.parents["SC-002"] == "SC-001"
    expected = dict(
        zip(
            refs(range(1, 9)),
            [None, "SC-001", "SC-001", "SC-002", "SC-001", "SC-001", None, None],
            strict=True,
        )
    )
    assert len(result.owners) == len(expected)
    assert dict(result.owners) == expected


def test_generated_membership(site):
    """TST-38 (REQ-003, REQ-015, REQ-050): only effective generated content is in scope."""
    site.put("data.json", '{"first":"REF-102","last":"REF-103","hidden":"REF-104"}')
    result, membership = observed(
        site,
        dedent("""\
        # Title

        REF-101.

        ```{datatemplate:json} data.json

        ^SC-001 First {{ data.first }}
        last {{ data.last }}.

        {% if false %}{{ data.hidden }}{% endif %}

        Other REF-105.
        ```

        REF-108.
        """),
        'extensions += ["sphinxcontrib.datatemplates"]\n',
    )
    assert result.ids["SC-001"] == "paragraph"
    assert membership == {"SC-001": refs([2, 3])}
    expected = dict(
        zip(refs([1, 2, 3, 5, 8]), [None, "SC-001", "SC-001", None, None], strict=True)
    )
    assert len(result.owners) == len(expected)
    assert dict(result.owners) == expected


def test_unknown_wrapper_membership(site):
    """TST-06, TST-32 (REQ-003, REQ-044): eligible paragraph, not a foreign wrapper."""
    extra = """
from docutils.parsers.rst import Directive

class ForeignWrapper(Directive):
    has_content = True

    def run(self):
        node = nodes.container()
        self.state.nested_parse(self.content, self.content_offset, node)
        return [node]

setup_probe = setup

def setup(app):
    setup_probe(app)
    app.add_directive("foreign-wrapper", ForeignWrapper)
"""
    result, membership = observed(
        site,
        dedent("""\
            # Title

            REF-101.

            ```{foreign-wrapper}
            REF-102.

            ^SC-001 Middle REF-103.

            REF-104.
            ```

            REF-108.
            """),
        extra,
    )
    assert result.ids["SC-001"] == "paragraph"
    assert membership == {"SC-001": refs([3])}
    assert result.owners == list(
        zip(refs([1, 2, 3, 4, 8]), [None, None, "SC-001", None, None], strict=True)
    )


@pytest.mark.parametrize("syntax", ["colon", "backtick", "rst"])
def test_grid_item_detached_membership(site, syntax):
    """TST-06, TST-32 (REQ-003, REQ-044): detached grid item boundary."""
    configure(site)
    body = dedent("""\
        ::::{grid} 2
        :::{grid-item}
        REF-102.

        REF-103.
        :::

        ^SC-001

        :::{grid-item}
        REF-104.
        :::
        ::::
        """)
    if syntax == "backtick":
        body = body.replace("::::", "````").replace(":::", "```")
    elif syntax == "rst":
        body = dedent("""\
            ```{eval-rst}
            .. grid:: 2

               .. grid-item::

                  REF-102.

                  REF-103.

               ^SC-001

               .. grid-item::

                  REF-104.
            ```
            """)
    source = f"# Title\n\nREF-101.\n\n{body}\nREF-108.\n"
    result = site.model(source, strict=True)
    membership = json.loads(
        (site.base / "scope-probe.json").read_text(encoding="utf-8")
    )
    assert result.ids["SC-001"] == "grid-item"
    assert membership == {"SC-001": refs([2, 3])}
    assert result.owners == list(
        zip(refs([1, 2, 3, 4, 8]), [None, "SC-001", "SC-001", None, None], strict=True)
    )

    assert result.model["diagnostics"] == []
    assert result.statuscode == 0, result.warnings
    assert result.warnings == ""
    definition = next(a for a in result.model["items"] if a["id"] == "SC-001")
    assert definition["placement"] == "detached"
    assert definition["location"]["line"] == next(
        i for i, line in enumerate(source.splitlines(), 1) if "^SC-001" in line
    )


@pytest.mark.parametrize("syntax", ["myst", "rst"])
@pytest.mark.parametrize("invalid", ["Plain text.", r"\^SC-001", "^SC-001 extra"])
def test_grid_native_invalid_children_still_warn(site, invalid, syntax):
    """TST-06, TST-32 (REQ-003, REQ-044): do not bypass native validation."""
    configure(site)
    if syntax == "rst":
        body = f"```{{eval-rst}}\n.. grid:: 2\n\n   .. grid-item::\n\n      REF-102.\n\n   {invalid}\n```\n"
    else:
        body = f"::::{{grid}} 2\n:::{{grid-item}}\nREF-102.\n:::\n\n{invalid}\n::::\n"
    result = site.model("# Title\n\n" + body, strict=True)
    assert result.statuscode == 1
    assert "All children of a 'grid-row' should be 'grid-item'" in result.warnings


def test_grid_forward_marker_stays_invalid(site):
    """TST-06, TST-32 (REQ-003, REQ-044): no forward association."""
    configure(site)
    result = site.model(
        "# Title\n\n::::{grid} 2\n^SC-001\n\n:::{grid-item}\nREF-102.\n:::\n::::\n",
        strict=True,
    )
    assert result.statuscode == 1
    assert "design.grid" in result.warnings
    assert "SC-001" not in result.ids


def test_grid_detached_marker_allocation_and_html(site):
    """TST-06, TST-12, TST-32 (REQ-003, REQ-011, REQ-044): native output and bytes."""
    from sphinx_tracey.cli import main

    configure(site)
    source = "# Title\n\n::::{grid} 2\n:::{grid-item}\nREF-102.\n:::\n\n^SC-000\n\n:::{grid-item}\nREF-103.\n:::\n::::\n"
    site.index(source)
    assert main(["allocate", str(site.src)]) == 0
    assert site.read().decode() == source.replace("^SC-000", "^SC-001")
    site.index(site.read().decode() + "\nA mention of SC-001.\n")
    result = site.build(strict=True)
    assert result.statuscode == 0, result.warnings
    body = result.body()
    assert "[SC-001]" in body
    assert "^SC-001" not in body
    assert "href=" in body and "tracey-ref" in body
