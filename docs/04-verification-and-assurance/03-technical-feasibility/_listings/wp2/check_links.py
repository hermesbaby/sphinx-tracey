"""Check actual PDF destinations against the LaTeX label map and HTML links."""

import argparse
import re
from pathlib import Path

from pypdf import PdfReader

IDS = {"REQ-001": "index", "req-001": "other", "REQ-002": "index", "REQ-003": "index"}


def check(html, latex):
    expected = []
    aux = (latex / "probe.aux").read_text()
    for identifier, document in IDS.items():
        anchor = "trace-" + identifier.encode().hex()
        assert f'id="{anchor}"' in (html / f"{document}.html").read_text()
        for source in IDS.values():
            page = (html / f"{source}.html").read_text()
            href = ("" if source == document else f"{document}.html") + "#" + anchor
            assert f'href="{href}"' in page, href
        label = f"{document}:{anchor}"
        line = next(
            line
            for line in aux.splitlines()
            if line.startswith(r"\newlabel{" + label + "}")
        )
        match = re.search(r"\{(section[^{}]+)\}\{\}\}$", line)
        assert match, label
        expected.append(match[1])
    assert len(set(expected)) == 4
    reader = PdfReader(latex / "probe.pdf")
    actual = []
    for page in reader.pages:
        for ref in page.get("/Annots", []):
            action = ref.get_object().get("/A")
            if action and action.get("/S") == "/GoTo":
                destination = action["/D"]
                assert destination in reader.named_destinations
                if destination in expected:
                    actual.append(destination)
    assert actual == expected * 2, actual
    assert any(
        item.get("/Title") == "[REQ-003]"
        for item in reader.outline
        if isinstance(item, dict)
    )
    print(
        "HTML: four exact anchors, eight links; PDF: eight verified GoTo links, four distinct destinations, heading bookmark"
    )
    print(dict(zip(IDS, expected, strict=True)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("html", type=Path)
    parser.add_argument("latex", type=Path)
    args = parser.parse_args()
    check(args.html, args.latex)
