"""Bootstrap documentation: no dependency on unimplemented Tracey code."""
from importlib.util import find_spec

project = "sphinx-tracey"
extensions = ["myst_parser"]
if find_spec("sphinx_filetree") is not None:
    extensions.append("sphinx_filetree")
# Enable sphinx_tracey explicitly when the implementation is ready.
root_doc = "index"
exclude_patterns = ["_build", "**/_listings/**", "**/_attachments/**", "**/_figures/**"]
html_theme = "alabaster"
myst_enable_extensions = ["deflist"]

# Dogfood PDF: one compact Sphinx howto document including the complete documentation tree.
latex_engine = "pdflatex"
latex_documents = [
    (root_doc, "sphinx-tracey.tex", "sphinx-tracey", "sphinx-tracey contributors", "howto"),
]
