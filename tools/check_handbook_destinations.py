"""Verify actual rendered external Handbook destinations (TST-54)."""

import argparse
from html.parser import HTMLParser
from pathlib import Path

from pypdf import PdfReader

BASE = "https://hermesbaby.github.io/engineering-handbook/"
EXPECTED = {
    BASE + "02-methodology.html#HB-001",
    BASE + "02-methodology.html#HB-002",
    BASE + "04-conventions.html#HB-003",
    BASE + "02-methodology.html#HB-004",
}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.uris = set()

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.uris.update(value for key, value in attrs if key == "href" and value)


def check_uris(uris):
    missing = EXPECTED - uris
    if missing:
        msg = f"Missing exact Handbook destinations: {sorted(missing)}"
        raise ValueError(msg)


def check_html(path):
    parser = Links()
    parser.feed(path.read_text(encoding="utf-8"))
    check_uris(parser.uris)


def check_pdf(path):
    uris = set()
    for page in PdfReader(path).pages:
        for reference in page.get("/Annots", []):
            annotation = reference.get_object()
            action = annotation.get("/A")
            if action and action.get_object().get("/S") == "/URI":
                uris.add(str(action.get_object()["/URI"]))
    check_uris(uris)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--html", type=Path)
    source.add_argument("--pdf", type=Path)
    args = parser.parse_args()
    if args.html:
        check_html(args.html)
    else:
        check_pdf(args.pdf)
    print("Verified four exact external Handbook destinations in rendered output.")
