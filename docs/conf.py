"""Dogfood the recovered Tracey implementation; Filetree is mandatory for release."""

import os
import shutil
import subprocess
import sys
import tempfile
from importlib.util import find_spec
from pathlib import Path

from sphinx.errors import ExtensionError
from sphinx.transforms.post_transforms.images import ImageConverter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pdf.figures import AdaptiveFigureTranslator
from _pdf.layout import paginate_pdf_tables, prepare_pdf

project = "sphinx-tracey"
author = "sphinx-tracey contributors"
extensions = ["myst_parser", "sphinxcontrib.plantuml"]
plantuml_output_format = "svg_img"
plantuml_latex_output_format = "svg_pdf"
if find_spec("sphinx_filetree") is not None:
    extensions.append("sphinx_filetree")
# Enable Tracey in ordinary documentation builds. Missing Filetree is accepted
# only for intermediate dogfooding, never for a release.
if (
    os.environ.get("TRACEY_DOCS_DOGFOOD") == "1"
    and find_spec("sphinx_filetree") is None
):
    raise ExtensionError(
        "Full dogfooding requires the locked sphinx-filetree dependency"
    )
extensions.append("sphinx_tracey")
# The handbook is consumed read-only; a disposable local inventory can be
# supplied explicitly for independent verification.
tracey_inventory = [
    os.environ.get(
        "TRACEY_HANDBOOK_INVENTORY",
        "https://github.com/hermesbaby/engineering-handbook.git@f3e1b2242b5b064d6ec4f6b16de9f59bf73a6cf5",
    )
]
# CI dogfood may additionally publish to a disposable, local bare repository.
# Ordinary builds and the handbook input remain consumption-only.
verification_inventory = os.environ.get("TRACEY_DOCS_VERIFICATION_INVENTORY")
if verification_inventory:
    destination = Path(verification_inventory)
    if (
        not destination.is_absolute()
        or not destination.is_dir()
        or not destination.resolve().is_relative_to(
            Path(tempfile.gettempdir()).resolve()
        )
    ):
        raise ExtensionError("Verification publication requires a temporary repository")
    try:
        bare = subprocess.check_output(
            ["git", "-C", str(destination), "rev-parse", "--is-bare-repository"],
            text=True,
        ).strip()
        refs = subprocess.check_output(
            ["git", "-C", str(destination), "for-each-ref"], text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ExtensionError(
            "Verification inventory is not an empty bare Git repository"
        ) from exc
    if bare != "true" or refs:
        raise ExtensionError(
            "Verification inventory must be an empty bare Git repository"
        )
    tracey_inventory = {"consume": tracey_inventory, "publish": str(destination)}
tracey_constraints = [{"family": "REQ", "type": "verifies"}]
root_doc = "index"
exclude_patterns = [
    "_build",
    "**/_listings/**",
    "**/_attachments/**",
    "**/_figures/**",
    "_static/**",
    "_pdf/**",
]
html_theme = "alabaster"
html_baseurl = os.environ.get("TRACEY_DOCS_HTML_BASEURL", "")
html_static_path = ["_static"]
html_logo = "_static/branding/sphinx-tracey-logo.svg"
html_favicon = "_static/branding/sphinx-tracey-favicon.ico"
myst_enable_extensions = ["deflist"]

# Dogfood PDF: one compact Sphinx howto document including the complete documentation tree.
latex_engine = "pdflatex"
latex_documents = [
    (
        root_doc,
        "sphinx-tracey.tex",
        "Software Specification",
        author,
        "howto",
    ),
]
latex_additional_files = [
    "_pdf/tracey-layout.sty",
    "_pdf/adaptive-figures.sty",
    "_pdf/tracey-pdf-driver.sty",
]
latex_elements = {
    "figure_align": "!htb",
    "papersize": "a4paper",
    "pointsize": "10pt",
    "geometry": r"\usepackage[left=20mm,right=20mm,top=39mm,bottom=34mm,headheight=33pt,headsep=40pt,footskip=31pt]{geometry}",
    # Give long framed listings slightly more vertical room at page breaks.
    "sphinxsetup": "pre_padding-top=2pt,pre_padding-bottom=2pt",
    "preamble": r"\input{tracey-pdf-driver.sty}\input{tracey-layout.sty}\input{adaptive-figures.sty}",
    "maketitle": r"\TraceyCover",
}


# Keep the editable SVG as the single source. LaTeX cannot include SVG directly,
# so use Sphinx's image-conversion lifecycle to generate vector PDF in its build
# directory only. HTML continues to include the original SVG.
class SvgToPdfConverter(ImageConverter):
    conversion_rules = [("image/svg+xml", "application/pdf")]

    def is_available(self):
        if shutil.which("inkscape") is None:
            raise ExtensionError("Inkscape is required to build PDF from SVG figures")
        return True

    def convert(self, source, destination):
        try:
            subprocess.run(
                [
                    "inkscape",
                    str(source),
                    "--export-type=pdf",
                    f"--export-filename={destination}",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError) as exc:
            raise ExtensionError(f"SVG-to-PDF conversion failed: {exc}") from exc
        return True


def setup(app):
    app.set_translator("latex", AdaptiveFigureTranslator)
    app.add_post_transform(SvgToPdfConverter)
    app.connect("builder-inited", prepare_pdf)
    app.connect("doctree-resolved", paginate_pdf_tables)
