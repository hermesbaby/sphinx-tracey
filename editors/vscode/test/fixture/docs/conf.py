project = "Ventilator"
extensions = [
    "myst_parser",
    "sphinx_tracey",
    "sphinxcontrib.plantuml",
    "sphinxcontrib.mermaid",
]
myst_enable_extensions = ["colon_fence", "deflist", "dollarmath"]
exclude_patterns = ["_build", "drafts/**"]  # drafts are no documentation
tracey_vocabulary = {
    "files": ["vocabulary.yaml"],
    "inline": """
relationships:
  has:
    forward: has
    inverse: [is held by]
""",
}
