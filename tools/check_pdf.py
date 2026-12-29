"""Check the links and outline of a compiled PDF (REQ-024, REQ-040, TST-29)."""

from __future__ import annotations

import argparse
import re

from pypdf import PdfReader
from pypdf.errors import PdfReadError
from pypdf.generic import IndirectObject


def check_structure(path: str) -> list[str]:
    """Strictly parse every reachable PDF dictionary, including artwork."""
    try:
        reader = PdfReader(path, strict=True)
        pending = [reader.trailer]
        visited = set()
        while pending:
            value = pending.pop()
            if isinstance(value, IndirectObject):
                key = value.idnum, value.generation
                if key in visited:
                    continue
                visited.add(key)
                pending.append(value.get_object())
            elif isinstance(value, dict):
                pending.extend(value.values())
            elif isinstance(value, list):
                pending.extend(value)
    except PdfReadError as exc:
        return [f"invalid PDF structure: {exc}"]
    print(f"{path}: {len(visited)} reachable indirect objects parsed strictly")
    return []


def check(path: str) -> list[str]:
    """Return the problems of a PDF."""
    reader = PdfReader(path)
    destinations = set(reader.named_destinations)
    problems, links = [], 0
    for number, page in enumerate(reader.pages, 1):
        for annotation in page.get("/Annots") or []:
            action = annotation.get_object().get("/A", {})
            if action.get("/S") == "/GoTo":
                links += 1
                if action["/D"] not in destinations:
                    problems.append(f"page {number}: {action['/D']!r} does not exist")
    if not links or not reader.outline:
        problems.append("no internal links or no outline")
    print(
        f"{path}: {len(reader.pages)} pages, {links} internal links, "
        f"{len(destinations)} destinations, {len(problems)} problems"
    )
    return problems


def check_document_layout(path: str) -> list[str]:
    """Check the repository's cover and all numbered pages, not only TeX source."""
    reader = PdfReader(path)
    problems = []
    repository = "https://github.com/hermesbaby/sphinx-tracey"
    organization = "https://github.com/hermesbaby"
    if len(reader.pages) < 2:
        return ["cover or numbered pages missing"]
    cover_fields = (
        "sphinx-tracey",
        '"Sphinx, trace why!"',
        "Software Specification",
        "User Guide and Reference, Requirements,",
        "Architecture and Detailed Design, Test Specification,",
        "Technical Feasibility and Development Plan",
        "Version:",
        "SOURCE AND BUILD PROVENANCE",
        "Git describe",
        "Commit SHA",
        "Branch",
        "Nearest tag",
        "Commits since tag",
        "Working tree",
        "Commit date (UTC)",
        "Build date (UTC)",
        "Documentation source",
        "Organization",
        "Part of the HermesBaby ecosystem",
    )
    for index, page in enumerate(reader.pages):
        content = " ".join(page.extract_text().split())
        urls = {
            annotation.get_object().get("/A", {}).get("/URI")
            for annotation in page.get("/Annots") or []
        }
        fields = (
            cover_fields
            if index == 0
            else (
                "sphinx-tracey",
                "Software Specification",
                "Version:",
                "Git describe:",
                "Branch:",
                "github.com/hermesbaby/sphinx-tracey",
            )
        )
        for field in fields:
            if field not in content:
                problems.append(f"page {index + 1}: missing {field}")
        if repository not in urls:
            problems.append(f"page {index + 1}: missing repository link")
        if index == 0:
            if organization not in urls:
                problems.append("cover: missing HermesBaby organization link")
            if not re.search(r"Commit SHA (?:[0-9a-f]{40,64}|Unavailable)", content):
                problems.append(
                    "cover: missing full Git commit or explicit unavailable state"
                )
        elif not re.search(
            rf"(?<!\d){index}\s*/\s*{len(reader.pages) - 1}(?!\d)", content
        ):
            problems.append(f"page {index + 1}: incorrect running page total")
    return problems


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf")
    parser.add_argument(
        "--layout", action="store_true", help="check the project PDF layout"
    )
    args = parser.parse_args()
    found = check_structure(args.pdf)
    found.extend(check(args.pdf))
    if args.layout:
        found.extend(check_document_layout(args.pdf))
    print("\n".join(found))
    raise SystemExit(bool(found))
