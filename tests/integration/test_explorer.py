"""Actual native output and offline explorer acceptance (TST-53)."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest


def payload(html):
    return json.loads(
        re.search(
            r'<script type="application/json" class="tracey-explorer-data">(.*?)</script>',
            html,
            re.S,
        )[1]
    )


@pytest.fixture
def explorer_site(site):
    site.index(
        "# Root\n\n^SYS-001 System requirement.\n\n"
        "^REQ-001 Satisfies SYS-001.\n\n^TC-001 Verifies REQ-001.\n\n"
        "```{toctree}\nsub/explore\n```\n"
    )
    site.put("sub/explore.md", "# Explore\n")
    original = site.model(strict=True)
    view = "\n```{tracey-explorer}\n:view: table\n:family: REQ\n```\n"
    site.put("sub/explore.md", "# Explore\n" + view + view.replace("table", "matrix"))
    return site, original


def test_explorer_html_and_other_builders(explorer_site):
    """TST-53 (REQ-066, REQ-067): scoped HTML, native destinations and no facts."""
    site, original = explorer_site
    html = site.build(strict=True)
    assert html.statuscode == 0, html.warnings
    page = html.body("sub/explore")
    assert page.count('class="tracey-explorer"') == 2
    assert page.count('class="tracey-explorer-data"') == 1
    data = payload(page)
    assert {a["identity"]["id"] for a in data["model"]["artifacts"]} == {
        "REQ-001",
        "TC-001",
        "SYS-001",
    }
    assert any(a["href"] == "../index.html#REQ-001" for a in data["presentation"])
    model = site.model(strict=True)
    assert model.edges == original.edges
    assert model.owners == original.owners
    latex = site.build("latex", strict=True)
    assert latex.statuscode == 0, latex.warnings
    assert "tracey-explorer-data" not in next(latex.out.glob("*.tex")).read_text(
        encoding="utf-8"
    )


def test_explorer_browser(explorer_site):
    """TST-53 (REQ-066, REQ-067): real offline browser, independent controls."""
    site, _ = explorer_site
    built = site.build(strict=True)
    assert built.statuscode == 0, built.warnings
    script = Path(__file__).with_name("explorer_browser.cjs")
    node = shutil.which("node")
    if (
        not node
        or subprocess.run(
            [
                node,
                "-e",
                "const f=require('node:fs');const p=require('playwright');"
                "if(!f.existsSync(process.env.TRACEY_CHROMIUM||p.chromium.executablePath()))process.exit(1)",
            ],
            cwd=script.parent,
            capture_output=True,
        ).returncode
    ):
        if os.environ.get("TRACEY_REQUIRE_EXPLORER"):
            pytest.fail("Node and Playwright required")
        pytest.skip("needs Node, test-only Playwright and Chromium")
    subprocess.run(
        [node, str(script), str(built.out / "sub/explore.html")], check=True, timeout=60
    )


def test_portable_analysis_matches_python(site):
    """TST-53 (REQ-067): identical portable paths on actual TIF input."""
    from test_analysis_report import GRAPH

    from sphinx_tracey.analysis import Analysis, Query, Selection
    from sphinx_tracey.tif import load

    node = shutil.which("node")
    if not node:
        if os.environ.get("TRACEY_REQUIRE_EXPLORER"):
            pytest.fail("Node required")
        pytest.skip("needs Node")
    result = site.model(GRAPH, strict=True)
    model = load(result.out / "project.tracey.json")
    resource = Path(__file__).parents[2] / "src/sphinx_tracey/static/explorer.js"
    for direction in ("forward", "backward", "both"):
        for depth in (0, 1, 2):
            types = ("satisfies", "verifies")
            query = Query(
                Selection(families=("SYS",)),
                Selection(families=("TC",)),
                types,
                direction,
                depth,
            )
            expected = Analysis(model).query(query)
            script = """
const fs=require('node:fs');
const {analyze}=require(process.argv[1]);
const {model,source,target,types,direction,depth}=JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify(analyze(model,source,target,types,direction,depth)));
"""
            actual = subprocess.run(
                [node, "-e", script, str(resource)],
                input=json.dumps(
                    {
                        "model": model,
                        "source": expected["source"],
                        "target": expected["target"],
                        "types": types,
                        "direction": direction,
                        "depth": depth,
                    }
                ),
                text=True,
                encoding="utf-8",
                capture_output=True,
                check=True,
            )
            assert json.loads(actual.stdout) == expected


def test_inert_payload():
    """TST-53 (REQ-066): untrusted model text cannot terminate a data element."""
    from sphinx_tracey.explorer import inert_json

    text = {"title": "</script><img src=x onerror=alert(1)> & ä"}
    encoded = inert_json(text)
    assert "<" not in encoded and ">" not in encoded and "&" not in encoded
    assert json.loads(encoded) == text


def test_incremental_mentions_update_explorer(explorer_site):
    """TST-53 (REQ-066): ordinary mentions change data without a new edge."""
    site, _ = explorer_site
    first = site.build(strict=True)
    old = payload(first.body("sub/explore"))["model"]
    # An unowned occurrence in a separate document is not a new relationship.
    site.put("mention.md", "# Mention\n\nMentioning REQ-001 here.\n")
    site.index(site.read().decode().replace("sub/explore\n", "sub/explore\nmention\n"))
    changed = site.build(strict=True)
    assert changed.statuscode == 0, changed.warnings
    data = payload(changed.body("sub/explore"))["model"]
    assert len(data["occurrences"]) == len(old["occurrences"]) + 1
    site.put("mention.md", "# Mention\n\nMentioning REQ-001 and TC-001 here.\n")
    again = site.build(strict=True)
    assert again.statuscode == 0, again.warnings
    updated = payload(again.body("sub/explore"))["model"]
    assert len(updated["occurrences"]) == len(data["occurrences"]) + 1
    assert updated["relationships"] == data["relationships"]


def test_explorer_invalid_and_incomplete_evidence(site):
    """TST-53 (REQ-066): pending/unresolved evidence and untrusted title."""
    site.index(
        "# Root\n\n"
        "## `</script><img src=x onerror=alert(1)>` ^REQ-001\n\n"
        "Mention REQ-999 here.\n\n^TC-000 Pending test.\n\n"
        "```{tracey-explorer}\n:view: findings\n```\n"
    )
    result = site.build()
    data = payload(result.body())["model"]
    assert any(
        "REQ-999" == o["target"] and o["status"] != "resolved"
        for o in data["occurrences"]
    )
    assert [p["id"] for p in data["pending"]] == ["TC-000"]
    assert any("</script>" in a.get("title", "") for a in data["artifacts"])
    assert "<img src=x onerror=alert(1)>" not in result.body()


def test_explorer_dirhtml_and_singlehtml(explorer_site):
    """TST-53 (REQ-066): native HTML route variants share the same model."""
    site, _ = explorer_site
    built = site.build("dirhtml", strict=True)
    assert built.statuscode == 0, built.warnings
    page = (built.out / "sub/explore/index.html").read_text(encoding="utf-8")
    assert page.count('class="tracey-explorer-data"') == 1
    assert any(a["href"] == "../../#REQ-001" for a in payload(page)["presentation"])
    single = site.build("singlehtml", strict=True)
    assert single.statuscode == 0, single.warnings
    page = single.html()
    assert page.count('class="tracey-explorer-data"') == 1
    assert page.count('class="tracey-explorer"') == 2
    assert any(a["href"].endswith("#REQ-001") for a in payload(page)["presentation"])
