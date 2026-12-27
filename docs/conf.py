"""Dogfood the recovered Tracey implementation; Filetree is mandatory for release."""

import os
import shutil
import subprocess
from importlib.util import find_spec

from sphinx.errors import ExtensionError
from sphinx.transforms.post_transforms.images import ImageConverter

project = "sphinx-tracey"
extensions = ["myst_parser"]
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
tracey_constraints = [{"family": "REQ", "type": "verifies"}]
root_doc = "index"
exclude_patterns = [
    "_build",
    "**/_listings/**",
    "**/_attachments/**",
    "**/_figures/**",
    "_static/**",
]
html_theme = "alabaster"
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
        "sphinx-tracey",
        "sphinx-tracey contributors",
        "howto",
    ),
]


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
    app.add_post_transform(SvgToPdfConverter)
