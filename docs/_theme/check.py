"""Verify the HermesBaby theme, custom assets and portable PDF/repository links."""

import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.legacy_route = False
        self.legacy_data = []
        self.in_legacy_data = False
        self.header = False
        self.sidebar = False
        self.pdf_links = []
        self.css_links = []
        self.repo_links = []
        self.logo_links = []
        self.favicon_links = []
        self.ecosystem_links = []
        self.ecosystem_icons = []
        self.ecosystem_text = []
        self.in_ecosystem_link = False
        self.column_alignments = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "meta" and attrs.get("name") == "tracey-legacy-route":
            self.legacy_route = attrs.get("content") == "1"
        if tag == "script" and attrs.get("id") == "legacy-route":
            self.in_legacy_data = True
        self.header |= tag == "header" and "md-header" in classes
        self.sidebar |= "md-sidebar--primary" in classes
        if tag == "th":
            self.column_alignments.extend(
                c for c in classes if c in ("text-left", "text-center", "text-right")
            )
        if tag == "img" and "hermesbaby-project-logo" in classes:
            self.logo_links.append(attrs.get("src", ""))
        if tag == "img" and "hermesbaby-ecosystem-icon" in classes:
            self.ecosystem_icons.append(attrs.get("src", ""))
        if tag == "a":
            if "hermesbaby-ecosystem" in classes:
                self.in_ecosystem_link = True
                self.ecosystem_links.append(attrs.get("href", ""))
            if attrs.get("title") == "PDF" and "md-header-nav__button" in classes:
                self.pdf_links.append(attrs.get("href", ""))
            if "md-source" in classes:
                self.repo_links.append(attrs.get("href", ""))
        if tag == "link" and attrs.get("rel") == "icon":
            self.favicon_links.append(attrs.get("href", ""))
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.css_links.append(urlsplit(attrs.get("href", "")).path)

    def handle_data(self, data):
        if self.in_ecosystem_link:
            self.ecosystem_text.append(data)
        if self.in_legacy_data:
            self.legacy_data.append(data)

    def handle_endtag(self, tag):
        if tag == "a":
            self.in_ecosystem_link = False
        if tag == "script":
            self.in_legacy_data = False


def verify(root, project):
    root = root.resolve()
    css = root / "_static/custom.css"
    source_css = Path(__file__).parent / "static/custom.css"
    assert css.read_bytes() == source_css.read_bytes(), "Custom CSS was not copied"
    palette = dict(re.findall(r"--hb-([a-z]+):\s*(#[0-9A-F]{6});", css.read_text()))
    assert palette == {
        "orange": "#CF6B3B",
        "ivory": "#F3EEE1",
        "charcoal": "#382C29",
        "metal": "#C6CCCA",
        "petrol": "#426B6E",
    }, "Rendered stylesheet must use the exact HermesBaby brand palette"
    documents = [
        p
        for p in root.rglob("*.html")
        if not any(part.startswith("_") for part in p.relative_to(root).parts)
    ]
    assert root / "index.html" in documents
    assert any(p.parent != root for p in documents), "Expected nested pages"
    alignments = set()
    routes_path = (
        Path(__file__).parents[1] / "_extensions/binder_navigation/routes.json"
    )
    routes = (
        json.loads(routes_path.read_text(encoding="utf-8"))
        if routes_path.is_file()
        else {}
    )
    seen_routes = set()
    parsed_destinations = {}
    for path in documents:
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        relative = path.relative_to(root).as_posix()
        if relative in routes:
            assert page.legacy_route, f"{path}: missing legacy redirect marker"
            plan = json.loads("".join(page.legacy_data))
            expected = routes[relative]
            assert (path.parent / plan["default"]).resolve() == (
                root / expected["default"]
            ).resolve()
            assert {(path.parent / p).resolve() for p in plan["pages"]} == {
                (root / p).resolve() for p in expected["pages"]
            }
            for href in plan["fragments"].values():
                parts = urlsplit(href)
                destination = (path.parent / parts.path).resolve()
                assert destination.is_relative_to(root) and destination.is_file()
                if destination not in parsed_destinations:
                    target = Page()
                    target.feed(destination.read_text(encoding="utf-8"))
                    parsed_destinations[destination] = target.ids
                assert unquote(parts.fragment) in parsed_destinations[destination], href
            seen_routes.add(relative)
            continue
        assert not page.legacy_route, f"{path}: unexpected legacy route"
        alignments.update(page.column_alignments)
        if path == root / "index.html":
            assert page.ecosystem_links == ["https://github.com/hermesbaby"]
            assert "Part of the HermesBaby ecosystem" in " ".join(
                " ".join(page.ecosystem_text).split()
            )
            assert page.ecosystem_icons == [
                (
                    "https://raw.githubusercontent.com/hermesbaby/.github/"
                    "7970ed08663f67b9431c232e7ff73340747ffdcb/"
                    "branding/hermesbaby-favicon.svg"
                )
            ]
        else:
            assert not page.ecosystem_links, f"{path}: unexpected cover attribution"
        assert page.header and page.sidebar, f"{path}: missing Material navigation"
        assert any((path.parent / href).resolve() == css for href in page.css_links), (
            f"{path}: missing custom stylesheet"
        )
        assert (
            len(page.pdf_links) == 1
            and (path.parent / page.pdf_links[0]).resolve() == root / f"{project}.pdf"
        ), f"{path}: incorrect PDF header link"
        assert f"https://github.com/hermesbaby/{project}" in page.repo_links, (
            f"{path}: incorrect source link"
        )
        if project == "sphinx-tracey":
            expected_logo = root / "_static/sphinx-tracey-favicon.svg"
            assert (
                len(page.logo_links) == 2
                and all(
                    (path.parent / href).resolve() == expected_logo
                    for href in page.logo_links
                )
                and expected_logo.is_file()
            ), f"{path}: missing project logo"
            assert (
                len(page.favicon_links) == 1
                and (path.parent / page.favicon_links[0]).resolve()
                == root / "_static/sphinx-tracey-favicon.ico"
            )
        else:
            # Official Handbook uses the unmodified organization mark at its
            # authoritative, immutable source rather than copying the artwork.
            icon = (
                "https://raw.githubusercontent.com/hermesbaby/.github/"
                "7970ed08663f67b9431c232e7ff73340747ffdcb/"
                "branding/hermesbaby-favicon.svg"
            )
            assert page.logo_links == [icon, icon], f"{path}: missing HermesBaby icon"
            assert page.favicon_links == [icon], f"{path}: missing HermesBaby favicon"
    assert seen_routes == routes.keys(), "Missing legacy documentation routes"
    if project == "sphinx-tracey":
        reference = (
            root / "02-user-documentation/04-reference/04-generated-views.html"
        ).read_text(encoding="utf-8")
        assert "tracey-view tracey-matrix" in reference, (
            "Tracey matrix classes stripped"
        )
    assert "text-left" in alignments, "Expected explicitly left-aligned prose tables"
    if project == "sphinx-tracey":
        assert {"text-center", "text-right"} <= alignments, (
            "Expected centered status and right-aligned quantity columns"
        )
    print(
        f"Verified HermesBaby theme and relative links on {len(documents)} HTML pages."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("project")
    args = parser.parse_args()
    verify(args.directory, args.project)
