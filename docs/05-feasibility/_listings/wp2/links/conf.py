import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
extensions = ["myst_parser", "link_probe"]
project = "Tracey Link Probe"
latex_documents = [("index", "probe.tex", "Tracey Link Probe", "Tracey", "howto")]
