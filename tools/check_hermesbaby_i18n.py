"""TST-39 (REQ-051): run the actual pinned HermesBaby native i18n workflow."""

import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

from babel.messages import pofile


def run(root, *args):
    tracebacks = set(Path(tempfile.gettempdir()).glob("sphinx-err-*.log"))
    result = subprocess.run([sys.executable, "-m", "hermesbaby", *args], cwd=root)
    if result.returncode:
        # Only report tracebacks created by this invocation.
        for traceback in sorted(
            set(Path(tempfile.gettempdir()).glob("sphinx-err-*.log")) - tracebacks
        ):
            print(traceback.read_text(encoding="utf-8", errors="replace"), flush=True)
        result.check_returncode()


def main():
    for package in (
        "hermesbaby",
        "sphinx-tracey",
        "sphinx",
        "myst-parser",
        "myst-nb",
        "sphinx-intl",
    ):
        print(f"{package}=={version(package)}", flush=True)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        docs = root / "docs"
        docs.mkdir()
        (docs / "conf.py").write_text(
            'extensions.append("sphinx_tracey")\n'
            # This text-only localization fixture never invokes Draw.io. On
            # systems without Xvfb, skip only the unrelated display startup.
            "import shutil\n"
            'if shutil.which("Xvfb") is None:\n'
            "    def text_only(app, config):\n"
            "        config.drawio_headless = False\n"
            '    app.connect("config-inited", text_only, priority=0)\n',
            encoding="utf-8",
        )
        (docs / "index.md").write_text(
            "# Trace book ^DOC-001\n\n"
            "## Requirement ^REQ-001\n\n"
            "The system logs.\n\n"
            "## Test ^TC-001\n\n"
            "Verifies REQ-001.\n\n"
            "```{tracey-index}\n:columns: id,incoming,outgoing\n```\n",
            encoding="utf-8",
        )
        run(root, "i18n", "gettext")
        pot = root / "out/docs/gettext/index.pot"
        with pot.open("rb") as stream:
            catalog = pofile.read_po(stream)
        assert catalog.get("Requirement ^REQ-001") is not None
        run(root, "i18n", "update-po", "-l", "de", "-l", "fr")
        translations = {
            "de": ("Anforderung ^REQ-001", "Prüft REQ-001."),
            "fr": ("Exigence ^REQ-001", "Vérifie REQ-001."),
        }
        for lang, (heading, assertion) in translations.items():
            po = docs / f"_locales/{lang}/LC_MESSAGES/index.po"
            with po.open("rb") as stream:
                catalog = pofile.read_po(stream, locale=lang)
            catalog["Requirement ^REQ-001"].string = heading
            catalog["Verifies REQ-001."].string = assertion
            with po.open("wb") as stream:
                pofile.write_po(stream, catalog)
        run(root, "i18n", "update-po", "-l", "de", "-l", "fr")
        for lang, (heading, assertion) in translations.items():
            po = docs / f"_locales/{lang}/LC_MESSAGES/index.po"
            with po.open("rb") as stream:
                catalog = pofile.read_po(stream, locale=lang)
            assert catalog["Requirement ^REQ-001"].string == heading
            assert catalog["Verifies REQ-001."].string == assertion
            run(root, "html", "-l", lang)
            html = (root / f"out/docs/html/{lang}/index.html").read_text(
                encoding="utf-8"
            )
            assert heading.split()[0] in html
            assert 'id="REQ-001"' in html and 'id="TC-001"' in html
            assert 'href="#REQ-001"' in html
            assert assertion.split()[0] in html
        run(root, "html")
        html = (root / "out/docs/html/index.html").read_text(encoding="utf-8")
        assert "Requirement" in html and 'id="REQ-001"' in html


if __name__ == "__main__":
    main()
