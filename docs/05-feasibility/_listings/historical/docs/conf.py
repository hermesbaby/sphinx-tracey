"""Bootstrap documentation configuration; Tracey is not installed yet."""
project = "Sphinx Tracey"
extensions = ["myst_parser"]
myst_enable_extensions = ["colon_fence", "attrs_inline", "attrs_block", "deflist", "dollarmath"]
myst_heading_anchors = 6
root_doc = "index"
language = "en"
exclude_patterns = ["_build"]
numfig = True
nitpicky = True
html_theme = "alabaster"
latex_documents = [("index", "sphinx-tracey.tex", "Sphinx Tracey", "Sphinx Tracey contributors", "manual")]
