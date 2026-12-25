"""Build this documentation with both extensions (REQ-040, DD-17)."""

from importlib.metadata import version as distribution_version

project = "sphinx-tracey"
author = "Alexander Mann-Wahrenberg"
copyright = f"2026, {author}"
release = version = distribution_version("sphinx-tracey")

extensions = ["myst_parser", "sphinx_filetree", "sphinx_tracey"]
exclude_patterns = ["_build"]

myst_enable_extensions = ["colon_fence", "tasklist"]
myst_heading_anchors = 4

html_theme = "furo"

latex_documents = [("index", "sphinx-tracey.tex", project, author, "manual")]

# REQ-040: a requirement without a verifying scenario fails the strict build.
tracey_constraints = [{"family": "REQ", "type": "verifies"}]
