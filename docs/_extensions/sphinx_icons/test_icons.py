"""Verify the component specification with the pinned Lucide distribution.

Provision the distribution first: python docs/_extensions/sphinx_icons/provider.py
"""

import json
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

from docs._extensions.sphinx_icons import provider

COMPONENT = Path(__file__).resolve().parent
DOCS = COMPONENT.parents[1]
SVG = "{http://www.w3.org/2000/svg}"
CONF = """\
import sys
sys.path.insert(0, {docs!r})
project = "fixture"
extensions = ["myst_parser", "_extensions.sphinx_icons"{extra}]
exclude_patterns = ["_build"]
icons_cache = {cache!r}
latex_elements = {{"papersize": "a4paper"}}
latex_documents = [("index", "fixture.tex", "Fixture", "Test", "howto")]
"""
INDEX = """\
# Fixture

## {icon}`compass` Product overview

The {icon}`search` search function. Again {icon}`search`.

- {icon}`circle-check; style=success` Accepted

| State | Meaning |
| --- | --- |
| {icon}`shield-check; color=#123456; stroke-width=1` | Safe |

~~~{note}
{icon}`info; size=2em` Read this.
~~~

~~~{toctree}
nested/page
~~~
"""
NESTED = "# Details {icon}`settings`\n\nThe {icon}`search` icon.\n"


class Project:
    def __init__(self, root):
        self.root = root
        self.source = root / "source"
        self.configure()
        self.write("index.md", INDEX)
        self.write("nested/page.md", NESTED)

    def configure(self, cache=provider.CACHE, extra="", more=""):
        self.write(
            "conf.py",
            CONF.format(docs=str(DOCS), cache=str(cache), extra=extra) + more,
        )

    def write(self, name, text):
        path = self.source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def build(self, builder="html", *options, out="out", strict=True):
        output = self.root / out / builder
        command = [sys.executable, "-m", "sphinx", "-q", "-b", builder]
        command += ["-d", str(self.root / out / "doctrees" / builder), *options]
        command += ["-W", "--keep-going"] if strict else []
        result = subprocess.run(
            [*command, str(self.source), str(output)], capture_output=True, text=True
        )
        self.stderr = result.stderr
        self.failed = result.returncode != 0
        return output


@pytest.fixture
def project(tmp_path):
    return Project(tmp_path)


def names(folder, suffix=".svg"):
    """Return the icon names of the generated files, without the digest."""
    return sorted(p.name.rsplit("-", 1)[0] for p in folder.glob(f"*{suffix}"))


# ICON-TST-001 — Provider and role


def test_provider_matches_the_pinned_distribution():
    pin = provider.pin()
    archive = provider.Provider(provider.CACHE)
    with tarfile.open(provider.CACHE / pin["file"]) as upstream:
        nodes = json.load(upstream.extractfile("package/icon-nodes.json"))
        package = json.load(upstream.extractfile("package/package.json"))
    assert package["version"] == pin["version"]
    assert set(archive.names) == set(nodes) and len(nodes) > 2000
    for name in archive.names:
        assert archive.svg(name).startswith("<!-- @license lucide-static")
    # No copies of upstream graphics in the source directory.
    assert not list(COMPONENT.rglob("*.svg"))


def test_role_in_restructuredtext(project):
    project.write("rst.rst", ":orphan:\n\nTitle\n=====\n\n:icon:`compass`\n")
    out = project.build()
    assert not project.failed, project.stderr
    assert (out / "rst.html").read_text(encoding="utf-8").count('class="icon"') == 1


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("no-such-icon", "unknown icon 'no-such-icon'"),
        ("compas", "did you mean 'compass'?"),
        ("alert-circle", "use the canonical name 'circle-exclamation-point'"),
        ("Compass", "unknown icon 'Compass'"),
        ("../LICENSE", "unknown icon '../LICENSE'"),
        ("https://example.invalid/x.svg", "unknown icon 'https:"),
        ("compass; size=2px", "invalid value '2px' for the option 'size'"),
        ("compass; size=99em", "invalid value '99em' for the option 'size'"),
        ("compass; stroke-width=0", "invalid value '0' for the option 'stroke-width'"),
        ("compass; color=url(x)", "invalid value 'url(x)' for the option 'color'"),
        ("compass; color=#12", "invalid value '#12' for the option 'color'"),
        ("compass; style=none", "unknown style 'none'"),
        ("compass; onload=x", "unknown option 'onload'"),
        ("compass; size=1em; size=2em", "repeated option 'size'"),
        ("compass; size", "expected key=value instead of 'size'"),
    ],
)
def test_diagnostics(project, text, message):
    project.write("nested/page.md", f"# Page\n\nText\n\nSee {{icon}}`{text}`.\n")
    project.build()
    assert project.failed
    assert re.search(r"page\.md:5: WARNING: .*\[icons\.\w+\]", project.stderr)
    assert message in project.stderr
    # An unchanged document is read again, so that the problem is not forgotten.
    project.build()
    assert project.failed and message in project.stderr


def test_catalog(project):
    project.write("nested/page.md", "# Catalog\n\n~~~{icon-catalog}\n~~~\n")
    out = project.build()
    assert not project.failed, project.stderr
    page = (out / "nested/page.html").read_text(encoding="utf-8")
    listed = re.findall(r'<span class="pre">([a-z0-9-]+)</span>', page)
    expected = provider.Provider(provider.CACHE).names
    assert listed == sorted(expected)
    assert page.count('class="icon"') == len(expected)
    assert set(names(out / "_images")) == set(expected)


# ICON-TST-002 — On-demand and offline HTML


def test_html(project):
    out = project.build()
    assert not project.failed, project.stderr
    images = out / "_images"
    # Repeated and unreferenced icons add no files.
    assert names(images) == [
        "circle-check",
        "compass",
        "info",
        "search",
        "settings",
        "shield-check",
    ]
    assert "ISC License" in (images / "lucide-license.txt").read_text(encoding="utf-8")
    for page, count in (("index.html", 6), ("nested/page.html", 2)):
        text = (out / page).read_text(encoding="utf-8")
        icons = re.findall(r'<img class="icon"[^>]*>', text)
        assert len(icons) == count
        for icon in icons:
            source = re.search(r'src="([^"]+)"', icon)[1]
            assert ((out / page).parent / source).resolve().is_file()
            assert 'alt=""' in icon
    index = (out / "index.html").read_text(encoding="utf-8")
    assert index.count("height: 2em") == 1 and index.count("height: 1em") == 5
    (shield,) = images.glob("shield-check-*.svg")
    text = shield.read_text(encoding="utf-8")
    assert 'stroke="#123456"' in text and 'stroke-width="1"' in text
    assert "currentColor" not in text and "@license" in text


def test_native_headings_stay_plain(project):
    # This theme lists the headings of the page.
    project.configure(more='html_theme = "basic"\n')
    out = project.build()
    text = (out / "index.html").read_text(encoding="utf-8")
    assert 'id="product-overview"' in text
    assert ">Product overview</a>" in text  # table of contents
    nested = (out / "nested/page.html").read_text(encoding="utf-8")
    assert re.search(r"<title>Details\s", nested)
    assert 'href="nested/page.html">Details</a>' in text


def test_incremental_build_equals_clean_build(project):
    project.build()
    project.write("index.md", INDEX.replace("`compass`", "`compass; size=2em`"))
    incremental = project.build() / "index.html"
    clean = project.build(out="clean") / "index.html"
    assert not project.failed, project.stderr
    assert incremental.read_bytes() == clean.read_bytes()


def test_parallel_build_equals_serial_build(project):
    for number in range(8):
        project.write(f"p{number}.md", f"---\norphan: true\n---\n{NESTED}")
    serial = project.build()
    parallel = project.build("html", "-j", "4", out="parallel")
    assert not project.failed, project.stderr
    for page in serial.rglob("*.html"):
        assert page.read_bytes() == (parallel / page.relative_to(serial)).read_bytes()
    assert names(serial / "_images") == names(parallel / "_images")


@pytest.mark.parametrize("damage", ["missing", "changed"])
def test_unusable_cache(project, tmp_path, damage):
    cache = tmp_path / "cache"
    cache.mkdir()
    if damage == "changed":
        archive = cache / provider.pin()["file"]
        shutil.copyfile(provider.CACHE / archive.name, archive)
        with archive.open("ab") as stream:
            stream.write(b"x")
    project.configure(cache=cache)
    project.build()
    assert project.failed
    assert project.stderr.count("[icons.provider]") == 1
    assert "provider.py" in project.stderr
    assert not (tmp_path / "out/html/_images").exists()
    # No download took place, and the next build recovers without cleaning.
    assert [p.name for p in cache.iterdir()] == (
        [provider.pin()["file"]] if damage == "changed" else []
    )
    shutil.copyfile(
        provider.CACHE / provider.pin()["file"], cache / provider.pin()["file"]
    )
    out = project.build()
    assert not project.failed, project.stderr
    assert (out / "index.html").read_text(encoding="utf-8").count('class="icon"') == 6


def test_provisioning_rejects_another_archive(tmp_path):
    other = tmp_path / "other.tgz"
    other.write_bytes(b"not the pinned archive")
    with pytest.raises(provider.ProviderError, match="digest"):
        provider.provision(tmp_path / "cache", other.as_uri())
    assert not list((tmp_path / "cache").glob("*"))


def test_configured_style(project):
    project.configure(more='icons_styles = {"brand": {"color": "#cf6b3b"}}\n')
    project.write("nested/page.md", "# P\n\n{icon}`star; style=brand; size=3em`\n")
    out = project.build()
    assert not project.failed, project.stderr
    (star,) = (out / "_images").glob("star-*.svg")
    assert 'stroke="#cf6b3b"' in star.read_text(encoding="utf-8")


def test_other_builders_omit_icons(project):
    out = project.build("text")
    assert not project.failed, project.stderr
    assert "The  search function." in (out / "index.txt").read_text(encoding="utf-8")


# ICON-TST-003 — Actual vector PDF


@pytest.mark.skipif(
    not (shutil.which("inkscape") and shutil.which("latexmk")),
    reason="needs Inkscape and TeX",
)
def test_pdf(project):
    pypdf = pytest.importorskip("pypdf")
    out = project.build("latex")
    assert not project.failed, project.stderr
    expected = [
        "circle-check",
        "compass",
        "info",
        "search",
        "settings",
        "shield-check",
    ]
    assert names(out) == names(out, ".pdf") == expected
    assert (out / "lucide-license.txt").is_file()
    result = subprocess.run(
        ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", "fixture"],
        cwd=out,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout[-3000:]
    log = (out / "fixture.log").read_text(encoding="utf-8", errors="replace")
    assert "Token not allowed in a PDF string" not in log
    # Read the document without its build directory.
    single = shutil.copyfile(out / "fixture.pdf", project.root / "single.pdf")
    reader = pypdf.PdfReader(single)

    def titles(entries):
        for entry in entries:
            if isinstance(entry, list):
                yield from titles(entry)
            else:
                yield entry.title

    assert list(titles(reader.outline)) == ["Product overview", "Details"]
    forms = 0
    for page in reader.pages:
        for item in (page["/Resources"].get("/XObject") or {}).values():
            assert item.get_object()["/Subtype"] == "/Form"  # vector, not raster
            forms += 1
    assert forms >= len(expected)


# ICON-TST-004 — Tracey coexistence


def tracey(root, text):
    project = Project(root)
    project.configure(extra=', "sphinx_tracey"')
    (project.source / "nested/page.md").unlink()
    project.write("index.md", text)
    out = project.build("tracey")
    assert not project.failed, project.stderr
    model = json.loads((out / "index.tracey.json").read_text(encoding="utf-8"))
    return {
        "items": {
            (i["identity"]["id"], i.get("title"), i.get("scopeKind"))
            for i in model["items"]
        },
        "edges": {
            (r["source"]["id"], r["type"], r["target"]["id"])
            for r in model["relationships"]
        },
        "destinations": {(d["item"]["id"], d["uri"]) for d in model["destinations"]},
        "diagnostics": model["diagnostics"],
    }


def test_tracey_semantics_are_unchanged(tmp_path):
    text = """\
# Coexistence

## {icon}`shield; style=info` Speed limit ^REQ-001

Text about {icon}`heading-1; size=2em` the limit.

## Speed test {icon}`flask-conical` ^TST-001

A sentence with {icon}`check`. Verifies REQ-001.

| ID | Verifies | Note |
| --- | --- | --- |
| ^TST-002 | REQ-001 | {icon}`circle-check` Done |

- {icon}`link` See TST-001 for details.
"""
    plain = re.sub(r" ?\{icon\}`[^`]*`", "", text)
    with_icons = tracey(tmp_path / "icons", text)
    without = tracey(tmp_path / "plain", plain)
    assert with_icons == without
    assert ("TST-001", "verifies", "REQ-001") in with_icons["edges"]
    assert {i[0] for i in with_icons["items"]} == {"REQ-001", "TST-001", "TST-002"}


def test_icon_before_a_phrase_leaves_a_reference(tmp_path):
    """Any inline markup has this effect; the design documents the limit."""
    text = "# T\n\n^REQ-1 Requirement.\n\n## Test ^TST-1\n\n{} Verifies REQ-1.\n"
    for number, markup in enumerate(("{icon}`check`", "**Note**")):
        model = tracey(tmp_path / str(number), text.replace("{}", markup))
        assert model["edges"] == {("TST-1", "references", "REQ-1")}


def test_catalog_adds_no_items(tmp_path):
    model = tracey(tmp_path, "# Catalog\n\n~~~{icon-catalog}\n~~~\n")
    assert not model["items"] and not model["edges"] and not model["diagnostics"]


def test_component_is_independent():
    root = DOCS.parent
    project = (root / "pyproject.toml").read_text(encoding="utf-8")
    assert "lucide" not in project.lower()
    assert not [
        p
        for p in (root / "src").rglob("*.py")
        if "sphinx_icons" in p.read_text("utf-8")
    ]
    for path in (COMPONENT / "__init__.py", COMPONENT / "provider.py"):
        assert "sphinx_tracey" not in path.read_text(encoding="utf-8")
