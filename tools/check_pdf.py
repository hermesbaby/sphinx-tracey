"""Check the links and outline of a compiled PDF (REQ-024, REQ-040, TST-29)."""

from __future__ import annotations

import sys

from pypdf import PdfReader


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


if __name__ == "__main__":
    found = check(sys.argv[1])
    print("\n".join(found))
    raise SystemExit(bool(found))
