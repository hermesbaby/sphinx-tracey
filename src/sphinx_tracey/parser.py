"""Recognize carets while MyST parses its sources (ADR-006, EXP-01).

This module is the only one that touches MyST internals. It adds one inline
rule and two core rules to the native Markdown parser and three methods to
the native renderer. Everything else, including the decision whether an anchor
is valid at its place, happens later in the document tree.
"""

from __future__ import annotations

import re
from pathlib import Path
from types import FunctionType
from typing import Any

from docutils import nodes
from markdown_it import MarkdownIt
from markdown_it.rules_core import StateCore
from markdown_it.rules_inline import StateInline
from markdown_it.token import Token
from markdown_it.tree import SyntaxTreeNode
from myst_parser.parsers import sphinx_ as native

from .syntax import CANDIDATE, IDENTIFIER, WIKILINK, parse_identifier

#: Attribute of a transient inline node: (path, line, content, cell index).
CONTENT = "tracey_content"
SOURCE_LINES = "tracey_source_lines"
SOURCE_INPUT = "tracey_source_input"
#: Attribute of an anchor: (authored text, row in content, column in content).
ANCHOR = "tracey_anchor"
#: Attribute of an anchor that a substitution generated, with its line.
GENERATED = "tracey_generated"
#: Attribute of text that the author escaped.
LITERAL = "tracey_literal"
#: Attribute of Markdown emphasis, whose text is eligible, unlike that of roles.
MARKUP = "tracey_markup"

_ESCAPABLE = re.compile(rf"\^*{IDENTIFIER.pattern}")
#: A caret after these characters is an exponent, a fragment or other syntax.
_NOT_BEFORE = re.compile(r"[\w)\]}#^\\]")
#: The text inside of these raw HTML elements is not eligible.
_PROTECTING_TAG = re.compile(
    r"<(/?)(a|code|del|kbd|pre|s|samp|script|style)\b", re.IGNORECASE
)


def _caret_rule(state: StateInline, silent: bool) -> bool:
    """Consume a definition candidate (REQ-001, REQ-002)."""
    if state.src[state.pos] != "^" or state.linkLevel:
        return False
    if state.pos and _NOT_BEFORE.match(state.src[state.pos - 1]):
        return False
    match = CANDIDATE.match(state.src, state.pos)
    if match is None or match.end() > state.posMax:
        return False
    if any(m.start() < state.pos < m.end() for m in WIKILINK.finditer(state.src)):
        return False
    if not silent:
        token = state.push("tracey_anchor", "", 0)
        token.content = match.group()
        before = state.src[: state.pos]
        token.meta = {
            "tracey": "anchor",
            "row": before.count("\n"),
            "column": len(before) - before.rfind("\n") - 1,
        }
    state.pos = match.end()
    return True


def _escape_rule(state: StateCore) -> None:
    """Keep the intent of escapes before Markdown merges them into the text."""
    for block in state.tokens:
        if block.type == "inline" and any(
            t.type == "text_special" for t in block.children or ()
        ):
            block.children = _split_escapes(block.children)


def _split_escapes(tokens: list[Token]) -> list[Token]:
    result: list[Token] = []
    run: list[Token] = []

    def flush() -> None:
        text = "".join(token.content for token in run)
        special = []
        for token in run:
            special += [token.type == "text_special"] * len(token.content)
        spans = [
            m.span()
            for m in _ESCAPABLE.finditer(text)
            if any(special[slice(*m.span())])
        ]
        if not spans:
            result.extend(run)
        else:
            position = 0
            for start, end in [*spans, (len(text), len(text))]:
                if position < start:
                    token = Token("text", "", 0, content=text[position:start])
                    token.level = run[0].level
                    result.append(token)
                if start < end:
                    token = Token("tracey_literal", "", 0, content=text[start:end])
                    token.level = run[0].level
                    token.meta = {"tracey": "literal"}
                    result.append(token)
                position = end
        run.clear()

    for token in tokens:
        if token.type in ("text", "text_special"):
            run.append(token)
        else:
            flush()
            result.append(token)
    flush()
    return result


def _finish_rule(state: StateCore) -> None:
    """Turn the tokens into text, which native slugs and titles understand."""
    for block in state.tokens:
        if block.type == "inline":
            _finish(block.children or [])


def _finish(tokens: list[Token], plain: bool = False) -> None:
    protected = 0
    for token in tokens:
        if token.type in ("s_open", "link_open"):
            protected += 1
        elif token.type in ("s_close", "link_close"):
            protected -= 1
        elif token.type == "html_inline":
            match = _PROTECTING_TAG.match(token.content)
            if match:
                protected = max(0, protected + (-1 if match[1] else 1))
        elif token.type in ("tracey_anchor", "tracey_literal"):
            token.type = "text"
            if plain or protected:
                token.meta = {}
        elif token.children:  # the alternative text of an image
            _finish(token.children, plain=True)


def extend_markdown(md: MarkdownIt) -> MarkdownIt:
    """Add the caret syntax to a configured MyST parser."""
    md.inline.ruler.before("text", "tracey_anchor", _caret_rule)
    md.core.ruler.after("inline", "tracey_escape", _escape_rule)
    md.core.ruler.push("tracey_finish", _finish_rule)
    return md


def literal(text: str) -> nodes.inline:
    """Return text that is never a reference."""
    node = nodes.inline("", text)
    node[LITERAL] = True
    return node


def marker(text: str, config: Any) -> nodes.inline:
    """Return the visible identifier of a definition (REQ-022)."""
    identifier = parse_identifier(text[1:])
    if identifier is None:
        return nodes.inline("", text, classes=["tracey-invalid"])
    return nodes.inline(
        "",
        config.tracey_id_format.format(id=identifier.text),
        classes=["tracey-pending" if identifier.pending else "tracey-id"],
    )


class Renderer(native.SphinxRenderer):
    """Keep anchors and the provenance of inline content in the document tree."""

    #: The line of the substitution whose result is rendered.
    _tracey_generated: int | None = None

    @property
    def _tracey_translated(self) -> bool:
        """Sphinx parses each translated message as a separate document.

        It only replaces content; the authored message defines the semantics.
        """
        return str(self.document["source"]).endswith(":<translated>")

    def _witness(self, text, first, *, nested=False):
        """Check the rendered parser input against the original physical lines."""
        from .sources import SourceFile

        try:
            path = str(self.document["source"])
            file = SourceFile(Path(path), self.sphinx_env.config.source_encoding)
            lines = re.split(r"\r\n|\r|\n", text.rstrip("\n"))
            if not lines or first < 1:
                return None
            if len(file.lines) < first - 1 + len(lines):
                return None
            for index, line in enumerate(lines, first):
                physical = file.line(index)
                if physical != line and not (
                    nested
                    and physical.endswith(line)
                    and not physical[: len(physical) - len(line)].strip(" \t")
                ):
                    return None
            return path, file.digest, first, first + len(lines)
        except (OSError, UnicodeError, LookupError):
            return None

    def setup_render(self, options, md_env):
        super().setup_render(options, md_env)
        self._source_witness = self._witness(self.document.get(SOURCE_INPUT, ""), 1)
        if self._source_witness:
            path, digest, first, stop = self._source_witness
            self.document[SOURCE_LINES] = (path, digest, first, stop, first, stop)

    def _tag_source_lines(self, node, token):
        witness = self._source_witness
        if not witness or not token.map:
            return
        path, digest, start, end = witness
        first, stop = token.map
        # The deflist plugin maps a single-line term with equal endpoints.
        if token.type == "dt" and first == stop:
            stop += 1
        if start <= first < stop <= end + 1 and path == str(self.document["source"]):
            node[SOURCE_LINES] = (path, digest, first, stop, start, end)

    def add_line_and_source_path(self, node, token):
        super().add_line_and_source_path(node, token)
        if token.type in {
            "paragraph",
            "heading",
            "bullet_list",
            "ordered_list",
            "list_item",
            "blockquote",
            "table",
            "dl",
            "dt",
            "dd",
            "fence",
            "colon_fence",
            "code_block",
            "math_block",
            "alert",
        }:
            self._tag_source_lines(node, token)

    def render_table_row(self, token):
        parent = self.current_node
        super().render_table_row(token)
        self._tag_source_lines(parent[-1], token)

    def _tag_directive_root(self, parent, start, token):
        roots = [
            n
            for n in parent.children[start:]
            if isinstance(n, nodes.Element)
            and not isinstance(n, (nodes.target, nodes.system_message))
        ]
        if token.info.strip().startswith("{include}"):
            for root in roots:
                root["tracey_included"] = True
        elif len(roots) == 1 and SOURCE_LINES not in roots[0]:
            self._tag_source_lines(roots[0], token)

    def render_inline(self, token: SyntaxTreeNode) -> None:
        eligible = any(
            child.type not in ("image", "softbreak") for child in token.children
        )
        if (
            self._tracey_generated is not None
            or not eligible
            or self._tracey_translated
        ):
            super().render_inline(token)
            return
        cell = None
        if token.parent is not None and token.parent.type in ("td", "th"):
            row = token.parent.parent
            cell = next(
                i for i, child in enumerate(row.children) if child is token.parent
            )
        content = nodes.inline("", "")
        line = token.map[0] if token.map else 0
        content[CONTENT] = (str(self.document["source"]), line, token.content, cell)
        with self.current_node_context(content, append=True):
            super().render_inline(token)

    def render_text(self, token: SyntaxTreeNode) -> None:
        kind = (token.meta or {}).get("tracey")
        if kind == "anchor" and self._tracey_translated:
            self.current_node.append(marker(token.content, self.sphinx_env.config))
        elif kind == "anchor":
            node = nodes.inline("", token.content)
            node[ANCHOR] = (token.content, token.meta["row"], token.meta["column"])
            if self._tracey_generated is not None:
                node[GENERATED] = self._tracey_generated
            self.current_node.append(node)
        elif kind == "literal":
            self.current_node.append(literal(token.content))
        else:
            super().render_text(token)

    def nested_render_text(
        self, text, lineno, inline=False, temp_root_node=None, heading_offset=0
    ):
        from .adapters import attach_grid_markers, markdown_grid_marker

        parent = self.current_node
        previous = self._source_witness
        self._source_witness = (
            None if inline else self._witness(text, lineno + 1, nested=True)
        )
        try:
            super().nested_render_text(
                text, lineno, inline, temp_root_node, heading_offset
            )
        finally:
            self._source_witness = previous
        if not inline:
            attach_grid_markers(parent, markdown_grid_marker)

    def render_fence(self, token: SyntaxTreeNode) -> None:
        from myst_parser.mdit_to_docutils.base import token_line

        from .resources import DIAGRAM, diagram_format

        parent = self.current_node
        start = len(parent.children)
        super().render_fence(token)
        self._tag_directive_root(parent, start, token)
        name = token.info.strip().split(maxsplit=1)
        if name and diagram_format(name[0]):
            for node in parent.children[start:]:
                if isinstance(node, nodes.literal_block):
                    node[DIAGRAM] = (
                        diagram_format(name[0]),
                        None,
                        token.content,
                        token_line(token) + 1,
                        str(self.document["source"]),
                        token_line(token),
                    )

    def render_colon_fence(self, token: SyntaxTreeNode) -> None:
        # MyST dispatches eval-rst specially only for backtick fences.
        # Apply its native rST adapter to the equivalent enabled colon fence.
        if token.info.strip() == "{eval-rst}":
            self.render_restructuredtext(token)
        else:
            parent = self.current_node
            start = len(parent.children)
            super().render_colon_fence(token)
            self._tag_directive_root(parent, start, token)

    def render_restructuredtext(self, token: SyntaxTreeNode) -> None:
        from .adapters import render_rst

        render_rst(self, token)

    def run_directive(
        self,
        name,
        first_line,
        content,
        position,
        additional_options=None,
        *,
        block_text=None,
    ):
        from .adapters import observe_templates

        with observe_templates(self, name) as loaded:
            result = super().run_directive(
                name,
                first_line,
                content,
                position,
                additional_options,
                block_text=block_text,
            )
        if name not in {
            "container",
            "div",
            "compound",
            "card",
            "dropdown",
            "tab-set",
            "tab-item",
            "grid",
            "grid-item",
            "grid-item-card",
            "code",
            "code-block",
            "literalinclude",
        }:
            for node in result:
                if isinstance(node, nodes.container):
                    node["tracey_unknown_wrapper"] = True
        if name in {"xlsx-table", "excel-table", "spreadsheet-table"}:
            from .adapters import _disable

            for node in result:
                for group in node.findall(nodes.tgroup):
                    _disable(group)
        if name == "csv-table":
            from .adapters import map_csv

            map_csv(
                self,
                result,
                first_line,
                content,
                position,
                additional_options,
                block_text,
            )
        if name in {"uml", "plantuml", "mermaid"}:
            from .resources import annotate_diagram

            annotate_diagram(
                self,
                result,
                name,
                first_line,
                content,
                position,
                additional_options,
                block_text,
            )
        if name == "datatemplate" or name.startswith("datatemplate:"):
            from .adapters import map_generated

            map_generated(
                self,
                result,
                name,
                first_line,
                content,
                position,
                additional_options,
                block_text,
                loaded,
            )
        return result

    def render_em(self, token: SyntaxTreeNode) -> None:
        super().render_em(token)
        self.current_node[-1][MARKUP] = True

    def render_strong(self, token: SyntaxTreeNode) -> None:
        super().render_strong(token)
        self.current_node[-1][MARKUP] = True

    def render_span(self, token: SyntaxTreeNode) -> None:
        super().render_span(token)
        self.current_node[-1][MARKUP] = True

    def render_substitution(self, token: SyntaxTreeNode, inline: bool) -> None:
        """Substitutions must not generate artifacts or references (REQ-036)."""
        previous = self._tracey_generated
        if previous is None:
            self._tracey_generated = token.map[0] if token.map else 0
        node, first = self.current_node, len(self.current_node)
        try:
            super().render_substitution(token, inline)
        finally:
            self._tracey_generated = previous
        for index in range(first, len(node)):
            child = node[index]
            if isinstance(child, nodes.Text):
                node[index] = literal(str(child))
            elif isinstance(child, nodes.Element):
                child.attributes.pop(MARKUP, None)


def _create_md_parser(config: Any, renderer: Any) -> MarkdownIt:
    return extend_markdown(_native_create(config, Renderer))


_native_create = native.create_md_parser


def _rebind(function: FunctionType, **names: Any) -> FunctionType:
    """Copy a function that looks up some of its global names here.

    ``MystParser.parse`` creates its Markdown parser from two module globals
    and offers no other hook. The copy leaves MyST itself unpatched.
    """
    missing = set(names) - set(function.__code__.co_names)
    if missing:
        raise ImportError(
            f"sphinx-tracey does not support this version of myst-parser: {sorted(missing)}"
        )
    copy = FunctionType(
        function.__code__,
        {**function.__globals__, **names},
        function.__name__,
        function.__defaults__,
        function.__closure__,
    )
    copy.__kwdefaults__ = function.__kwdefaults__
    copy.__doc__ = function.__doc__
    return copy


class Parser(native.MystParser):
    """The native MyST parser with the caret syntax."""

    _parse = _rebind(native.MystParser.parse, create_md_parser=_create_md_parser)

    def parse(self, inputstring, document):
        document[SOURCE_INPUT] = inputstring
        try:
            return self._parse(inputstring, document)
        finally:
            document.attributes.pop(SOURCE_INPUT, None)
