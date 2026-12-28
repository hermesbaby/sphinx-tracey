"""PDF-only sizing of ordinary captioned figures, on top of Sphinx's writer."""

from pathlib import Path

from docutils import nodes
from sphinx.writers.latex import LaTeXTranslator
from sphinxcontrib.plantuml import plantuml


class AdaptiveFigureTranslator(LaTeXTranslator):
    """Retain native figure/caption markup and measure graphic and caption in TeX."""

    def _adaptive(self, node):
        return (
            isinstance(node, nodes.figure)
            and not self.table
            and not self.no_latex_floats
            and not self.in_minipage
            and node.get("align", "") not in {"left", "right"}
            and len(node.children) == 2
            and isinstance(node[1], nodes.caption)
            and (
                (isinstance(node[0], nodes.image) and "://" not in node[0]["uri"])
                or (
                    isinstance(node[0], plantuml)
                    and node[0].get(
                        "latex_format", self.builder.config.plantuml_latex_output_format
                    )
                    not in {"none", "tikz"}
                )
            )
        )

    def visit_figure(self, node):
        if not self._adaptive(node):
            return super().visit_figure(node)
        self.body.append("\n\\AdaptiveFigureRoom\n")
        # Allow float pages and preserve the ordinary float constraints that
        # protect surrounding non-floating text and tables.
        previous = self.elements["figure_align"]
        self.elements["figure_align"] = "htbp"
        try:
            super().visit_figure(node)
        finally:
            self.elements["figure_align"] = previous

    def visit_image(self, node):
        # The PlantUML LaTeX visitor creates its image as a child of the
        # directive node, which is itself the first child of the figure.
        is_uml = isinstance(node.parent, plantuml)
        figure = node.parent.parent if is_uml else node.parent
        if not self._adaptive(figure):
            return super().visit_image(node)
        self.body.append("\n\\begin{AdaptiveFigureGraphic}\n")
        uri = self.builder.images.get(node["uri"], node["uri"])
        automatic = (
            not is_uml
            and Path(uri).suffix.lower() in {".pdf", ".eps"}
            and not any(key in node for key in ("width", "height", "scale"))
            and "width" not in node.parent
        )
        if automatic:
            # Sphinx will further cap this preferred width to the page height.
            node["width"] = "100%"
        try:
            super().visit_image(node)
        finally:
            if automatic:
                del node["width"]
        self.body.append("\n\\end{AdaptiveFigureGraphic}\n")

    def visit_caption(self, node):
        if self._adaptive(node.parent):
            self.body.append("\n\\begin{AdaptiveFigureCaption}\n")
        super().visit_caption(node)

    def depart_caption(self, node):
        super().depart_caption(node)
        if self._adaptive(node.parent):
            self.body.append("\n\\end{AdaptiveFigureCaption}\n")
