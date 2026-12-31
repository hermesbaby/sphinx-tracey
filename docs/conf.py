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
from _extensions.binder_navigation import write_legacy_routes
from _pdf.figures import AdaptiveFigureTranslator
from _pdf.layout import paginate_pdf_tables, prepare_pdf

project = "sphinx-tracey"
author = "sphinx-tracey contributors"
extensions = ["myst_parser", "sphinxcontrib.plantuml", "_extensions.sphinx_icons"]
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
        "https://github.com/hermesbaby/engineering-handbook.git@9b31e95b113f4ed2c4b58693f20b2dc85407eaeb",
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
# Binder-only predicates. The package vocabulary and other projects remain unchanged.
tracey_vocabulary = {
    "inline": """
relationships:
  has:
    forward: has
    inverse: [is held by]
  refines:
    forward: refines
    inverse: [is refined by]
"""
}
tracey_constraints = [{"family": "REQ", "type": "verifies"}]
root_doc = "index"
exclude_patterns = [
    # The local icon extension maintains a separate component specification.
    "_extensions/sphinx_icons/docs",
    "_extensions/sphinx_icons/docs/**",
    "_build",
    "**/_listings/**",
    "**/_attachments/**",
    "**/_figures/**",
    "_static/**",
    "_pdf/**",
    "_theme/**",
]
# HermesBaby HTML presentation; keep the project-specific Sphinx/PDF setup.
html_theme = "sphinx_material"
html_title = "sphinx-tracey"
html_static_path = ["_static", "_theme/static"]
html_css_files = ["custom.css"]
templates_path = ["_theme/templates"]
html_show_sourcelink = True
html_sidebars = {
    "**": ["logo-text.html", "globaltoc.html", "localtoc.html", "searchbox.html"]
}
html_theme_options = {
    "repo_url": "https://github.com/hermesbaby/sphinx-tracey",
    "repo_name": "Code",
    "nav_title": html_title,
    "globaltoc_depth": 3,
    "globaltoc_collapse": "true",
    "globaltoc_includehidden": "true",
    "localtoc_label_text": "On this page",
    # Retain Tracey view classes used by the extension stylesheet.
    "table_no_strip": ["tracey-view"],
}
html_context = {"_pdf_basename": project}
html_baseurl = os.environ.get("TRACEY_DOCS_HTML_BASEURL", "")
html_logo = "_static/branding/sphinx-tracey-favicon.svg"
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
    "_pdf/listing-breaks.sty",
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
    "preamble": r"\input{tracey-pdf-driver.sty}\input{tracey-layout.sty}\input{listing-breaks.sty}\input{adaptive-figures.sty}",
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


def _material_cache_compatibility(app):
    # sphinx-material 0.0.36 puts callable classes in html_context at
    # builder-inited. Sphinx 9 cannot cache that configuration. Move
    # those helpers into the per-page context instead of silencing warnings.
    if app.builder.format == "html" and app.config.html_theme == "sphinx_material":
        from sphinx_material import update_table_classes

        # Theme auto-loading happens after config-inited in Sphinx 9.
        update_table_classes(app, app.config)
        for key in ("table_fix", "derender_toc"):
            app.config.html_context.pop(key, None)


def _material_page_context(app, pagename, templatename, context, doctree):
    if app.config.html_theme == "sphinx_material":
        from sphinx_material import get_html_context

        context.update(get_html_context())


def setup(app):
    app.connect("builder-inited", _material_cache_compatibility, priority=600)
    app.connect("html-page-context", _material_page_context)
    app.set_translator("latex", AdaptiveFigureTranslator)
    app.add_post_transform(SvgToPdfConverter)
    app.connect("builder-inited", prepare_pdf)
    app.connect("doctree-resolved", paginate_pdf_tables)
    app.connect("build-finished", write_legacy_routes)
