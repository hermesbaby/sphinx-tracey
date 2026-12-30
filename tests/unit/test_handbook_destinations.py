"""Positive and negative controls for exact rendered external destinations."""

import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfWriter
from pypdf.annotations import Link

CHECKER = Path(__file__).resolve().parents[2] / "tools/check_handbook_destinations.py"
BASE = "https://hermesbaby.github.io/engineering-handbook/"
EXPECTED = (
    BASE + "02-methodology.html#HB-001",
    BASE + "02-methodology.html#HB-002",
    BASE + "04-conventions.html#HB-003",
    BASE + "02-methodology.html#HB-004",
    BASE,
    BASE + "02-methodology.html",
    BASE + "03-standards.html",
    BASE + "04-conventions.html",
    BASE + "05-technology-profiles/index.html",
)


class HandbookDestinationTests(unittest.TestCase):
    def assert_check(self, flag, path, *, valid):
        result = subprocess.run(
            [sys.executable, str(CHECKER), flag, str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if valid:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Missing exact Handbook destinations", result.stderr)

    def test_exact_html_and_missing_case_sensitive_link(self):
        with TemporaryDirectory() as directory:
            page = Path(directory) / "tailoring.html"
            html = "".join(f'<a href="{uri}">item</a>' for uri in EXPECTED)
            page.write_text(html, encoding="utf-8")
            self.assert_check("--html", page, valid=True)
            page.write_text(html.replace("#HB-004", "#hb-004"), encoding="utf-8")
            self.assert_check("--html", page, valid=False)

    def test_exact_pdf_and_missing_case_sensitive_link(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "tailoring.pdf"
            for change in (False, True):
                writer = PdfWriter()
                writer.add_blank_page(width=200, height=200)
                for uri in EXPECTED:
                    if change:
                        uri = uri.replace("#HB-004", "#hb-004")
                    writer.add_annotation(0, Link(rect=(0, 0, 30, 30), url=uri))
                with path.open("wb") as stream:
                    writer.write(stream)
                self.assert_check("--pdf", path, valid=not change)

    def test_published_homepage_link_not_repository(self):
        with TemporaryDirectory() as directory:
            page = Path(directory) / "index.html"
            page.write_text(
                f'<a href="{BASE}">Engineering Handbook</a>', encoding="utf-8"
            )
            self.assert_check("--homepage", page, valid=True)
            page.write_text(
                '<a href="https://github.com/hermesbaby/engineering-handbook">'
                "Engineering Handbook</a>",
                encoding="utf-8",
            )
            self.assert_check("--homepage", page, valid=False)
