"""Render references and generated views with native nodes (REQ-022, REQ-024)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from docutils import nodes
from sphinx import addnodes
from sphinx.errors import NoUri
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util.nodes import make_refnode

from .collector import ELIGIBLE, atoms
from .parser import LITERAL
from .syntax import scan_references

if TYPE_CHECKING:
    from sphinx.builders import Builder

    from .domain import TraceyDomain


def remove_protection(root: nodes.Element) -> None:
    """Unwrap escaped and generated text; the marks are no part of the output."""
    for node in list(root.findall(nodes.inline)):
        if node.get(LITERAL):
            node.replace_self(node.children)


class Linker:
    """Create links from one document."""

    def __init__(self, domain: TraceyDomain, builder: Builder, docname: str) -> None:
        self.model = domain.model
        self.builder = builder
        self.docname = docname

    def link(self, text: str, docname: str | None = None) -> nodes.Node:
        """Return a link to an item, or its visible identifier."""
        trace_item = self.model.items.get(text)
        content = nodes.inline(text, text, classes=["tracey-ref"])
        if trace_item is None:
            content["classes"].append("tracey-undefined")
            return content
        external = trace_item.external
        if external:
            if not external.uri:
                return content
            title = (
                f"{trace_item.title} ({external.project})"
                if trace_item.title
                else external.project
            )
            return nodes.reference(
                "", "", content, internal=False, refuri=external.uri, reftitle=title
            )
        target = trace_item.definition
        return self.page(
            target.docname, target.anchor, content, trace_item.title, docname
        )

    def page(
        self,
        target: str,
        anchor: str,
        content: nodes.Node,
        title: str | None = None,
        docname: str | None = None,
    ) -> nodes.Node:
        """Return a native link to a document, if this output contains it."""
        try:
            return make_refnode(
                self.builder,
                docname or self.docname,
                target,
                anchor,
                content,
                title or None,
            )
        except NoUri:
            return content


class ResolveReferences(SphinxPostTransform):
    """Link bare references, using the complete registry (REQ-014)."""

    default_priority = 5  # before the native references

    def run(self, **kwargs: object) -> None:
        from .views import render, tracey_view

        domain: TraceyDomain = self.env.get_domain("tracey")
        if domain.model is None:
            return
        builder = domain.app.builder
        linker = Linker(domain, builder, self.env.docname)
        for block in list(self.document.findall(nodes.Element)):
            if block.get(ELIGIBLE) and self.can_link(block, builder):
                self.resolve(block, linker)
        remove_protection(self.document)
        for view in list(self.document.findall(tracey_view)):
            linker.docname = self.origin(view)
            view.replace_self(render(view, domain, linker))

    def can_link(self, block: nodes.Element, builder: Builder) -> bool:
        """Keep LaTeX bookmarks and lists of figures free of links (REQ-024)."""
        return builder.format != "latex" or not isinstance(
            block, nodes.title | nodes.caption
        )

    def origin(self, node: nodes.Element) -> str:
        """Return the document of a node, also in assembled documents."""
        while node is not None:
            if isinstance(node, addnodes.start_of_file):
                return node["docname"]
            node = node.parent
        return self.env.docname

    def resolve(self, block: nodes.Element, linker: Linker) -> None:
        texts = {
            id(atom.node): atom.node for atom in atoms(block) if atom.kind == "text"
        }
        for text in texts.values():
            result: list[nodes.Node] = []
            position = 0
            for start, word in scan_references(str(text)):
                if not self.is_reference(word, linker):
                    continue
                if start > position:
                    result.append(nodes.Text(text[position:start]))
                result.append(linker.link(word, self.origin(block)))
                position = start + len(word)
            if result:
                if position < len(text):
                    result.append(nodes.Text(text[position:]))
                parent = text.parent
                index = next(i for i, c in enumerate(parent.children) if c is text)
                parent[index : index + 1] = result

    @staticmethod
    def is_reference(word: str, linker: Linker) -> bool:
        return word in linker.model.items or word in linker.model.unresolved
