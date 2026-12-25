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
