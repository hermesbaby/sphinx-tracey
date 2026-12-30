"""Recognize carets while MyST parses its sources (ADR-006, EXP-01).

This module is the only one that touches MyST internals. It adds one inline
rule and two core rules to the native Markdown parser and three methods to
the native renderer. Everything else, including the decision whether an anchor
is valid at its place, happens later in the document tree.
"""

from __future__ import annotations

import re
from contextlib import contextmanager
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
SOURCE_CONTEXT = "tracey_source_context"
INCLUDES = "tracey_includes"
SOURCE_INPUT = "tracey_source_input"
#: Attribute of an anchor: (authored text, row in content, column in content).
ANCHOR = "tracey_anchor"
#: Attribute of an anchor that directly follows a native footnote reference.
AFTER_FOOTNOTE = "tracey_after_footnote"
#: Attribute of an anchor that a substitution generated, with its line.
GENERATED = "tracey_generated"
#: Attribute of text that the author escaped.
LITERAL = "tracey_literal"
#: Attribute of Markdown emphasis, whose text is eligible, unlike that of roles.
MARKUP = "tracey_markup"

_ESCAPABLE = re.compile(rf"\^*{IDENTIFIER.pattern}")
#: A caret after these characters is an exponent, a fragment or other syntax.
_NOT_BEFORE = re.compile(r"[\w)\]}#^\\]")
#: Unlike an exponent, this was meant as a definition.
_LOST = re.compile(r"\^+[A-Za-z]")
#: The text inside of these raw HTML elements is not eligible.
_PROTECTING_TAG = re.compile(
    r"<(/?)(a|code|del|kbd|pre|s|samp|script|style)\b", re.IGNORECASE
)


def _caret_rule(state: StateInline, silent: bool) -> bool:
    """Consume a definition candidate (REQ-001, REQ-002)."""
    if state.src[state.pos] != "^" or state.linkLevel:
        return False
    after_footnote = not silent and _follows_footnote(state)
    if state.pos and not after_footnote and _NOT_BEFORE.match(state.src[state.pos - 1]):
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
            "after_footnote": after_footnote,
        }
    state.pos = match.end()
    return True


def _follows_footnote(state: StateInline) -> bool:
    """Tell whether an author forgot the space in ``Text[^1]^REQ-001``.

    The collector reports it, because the definition would be lost silently.
    """
    return (
        not state.pending
        and bool(state.tokens)
        and state.tokens[-1].type == "footnote_ref"
        and _LOST.match(state.src, state.pos) is not None
    )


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
    """Turn tokens into native text and retain protected source spans."""
    protected = state.env.pop("_tracey_inline_protected", {})
    for block in state.tokens:
        if block.type == "inline":
            _finish(block.children or [])
            spans = protected.get(block.content, ())
            if spans:
                block.meta["tracey_protected"] = tuple(sorted(set(spans)))


def _observe_protected_rules(md):
    # These are the active native inline decisions, not a second Markdown grammar.
    ruler = md.inline.ruler
    for rule in list(ruler.__rules__):
        if (
            rule.name not in {"link", "image", "autolink", "html_inline", "backticks"}
            or not rule.enabled
        ):
            continue

        def observe(state, silent, native_rule=rule.fn):
            start = state.pos
            matched = native_rule(state, silent)
            if matched and not silent and state.pos > start:
                state.env.setdefault("_tracey_inline_protected", {}).setdefault(
                    state.src, []
                ).append((start, state.pos))
            return matched

        ruler.at(rule.name, observe, {"alt": rule.alt})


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
    _observe_protected_rules(md)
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
        tracey_identifier=identifier.text,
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
        self._include_chain = ()
        self._include_pending = None
        self._source_shift = 0
        self._synthetic_nested = False
        self._list_table = None
        self._last_generated_origin = None
        self.document[INCLUDES] = []
        if self._source_witness:
            path, digest, first, stop = self._source_witness
            self.document[SOURCE_LINES] = (path, digest, first, stop, first, stop)

    def _tag_source_lines(self, node, token):
        node[SOURCE_CONTEXT] = self._include_chain
        witness = self._source_witness
        if not witness or not token.map:
            return
        path, digest, start, end = witness
        first, stop = (n + self._source_shift for n in token.map)
        # The deflist plugin maps a single-line term with equal endpoints.
        if token.type == "dt" and first == stop:
            stop += 1
        if start <= first < stop <= end + 1 and path == str(self.document["source"]):
            node[SOURCE_LINES] = (path, digest, first, stop, start, end)

    def add_line_and_source_path(self, node, token):
        super().add_line_and_source_path(node, token)
        if isinstance(node, nodes.footnote) or token.type in {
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

    def render_code_block(self, token):
        parent = self.current_node
        super().render_code_block(token)
        self._tag_source_lines(parent[-1], token)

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
        name = token.info.strip().split(maxsplit=1)[0] if token.info.strip() else ""
        if name == "{include}" and not (
            len(roots) == 1 and isinstance(roots[0], nodes.literal_block)
        ):
            return
        if len(roots) == 1 and (SOURCE_LINES not in roots[0] or name == "{table}"):
            self._tag_source_lines(roots[0], token)
        if len(roots) == 1 and token.info.strip().startswith("{glossary}"):
            self._glossary_ranges(roots[0], token)
        if token.info.strip().startswith(("{datatemplate}", "{datatemplate:")):
            origin = self._last_generated_origin
            self._last_generated_origin = None
            if origin is not None:
                marker = nodes.Element()
                self._tag_source_lines(marker, token)
                self.document[INCLUDES].append(
                    {
                        "parent": self._include_chain,
                        "invocation": marker.get(SOURCE_LINES),
                        "source": None,
                        "generated": origin,
                    }
                )
        if name == "{literalinclude}" and len(roots) == 1:
            self.document[INCLUDES].append(
                {
                    "parent": self._include_chain,
                    "invocation": roots[0].get(SOURCE_LINES),
                    "source": self._literal_source(roots, token),
                }
            )
        if len(roots) == 1 and roots[0].get("tracey_external_bytes"):
            root = roots[0]
            events = self.document[INCLUDES]
            child_chain = (*self._include_chain, len(events))
            events.append(
                {
                    "parent": self._include_chain,
                    "invocation": root.get(SOURCE_LINES),
                    "source": None,
                    "bytes": root["tracey_external_bytes"],
                }
            )
            for row in root.findall(nodes.row):
                for node in row.findall(nodes.Element):
                    node[SOURCE_CONTEXT] = child_chain

    def _glossary_ranges(self, root, token):
        """Map native glossary term offsets to the one witnessed physical body."""
        from .sources import SourceFile

        witness = root.get(SOURCE_LINES)
        if not witness:
            return
        path, digest, first, stop, start, end = witness
        file = SourceFile(Path(path), self.sphinx_env.config.source_encoding)
        items = list(root.findall(nodes.definition_list_item))
        terms = [
            term
            for item in items
            for term in item.children
            if isinstance(term, nodes.term)
        ]
        if not terms or any(t.line is None or not t.rawsource for t in terms):
            return
        offsets = [
            base
            for base in range(first + 1, stop)
            if all(
                first < base + t.line < stop
                and file.line(base + t.line).strip() == t.rawsource.strip()
                for t in terms
            )
        ]
        if len(offsets) != 1:
            return
        base = offsets[0]
        for item in items:
            own = [t for t in item.children if isinstance(t, nodes.term)]
            if not own:
                continue
            begin = min(base + t.line for t in own)
            finish = min(
                (
                    base + t.line
                    for t in terms
                    if base + t.line > max(base + o.line for o in own)
                ),
                default=stop - 1,
            )
            item[SOURCE_LINES] = (path, digest, begin, finish, start, end)
            item[SOURCE_CONTEXT] = self._include_chain
            for term in own:
                n = base + term.line
                term[SOURCE_LINES] = (path, digest, n, n + 1, start, end)
                term[SOURCE_CONTEXT] = self._include_chain
                for inline in term.findall(nodes.inline):
                    if CONTENT in inline:
                        value = inline[CONTENT]
                        inline[CONTENT] = (value[0], n, *value[2:])

    def _literal_source(self, roots, token):
        """Witness the actual native literal output, not a second directive run."""
        from .sources import SourceFile

        # A transformed or discontinuous listing may not have an authored slice.
        if re.search(
            r"(?m)^\s*:(?:dedent|prepend|append|diff|tab-width):", token.content
        ):
            return None
        blocks = [n for root in roots for n in root.findall(nodes.literal_block)]
        if len(blocks) != 1 or not blocks[0].get("source"):
            return None
        try:
            path = str(Path(blocks[0]["source"]).resolve())
            file = SourceFile(Path(path), self.sphinx_env.config.source_encoding)
            lines = blocks[0].rawsource.splitlines()
            found = [
                i
                for i in range(len(file.lines))
                if lines and file.lines[i : i + len(lines)] == lines
            ]
            if len(found) == 1:
                return path, file.digest, found[0] + 1, found[0] + 1 + len(lines)
        except (OSError, UnicodeError, LookupError, TypeError):
            pass
        return None

    @contextmanager
    def _include(self, token):
        """Observe the native include call, without independently parsing its file."""
        if not token.info.strip().startswith("{include}"):
            yield None
            return
        marker = nodes.Element()
        self._tag_source_lines(marker, token)
        events = self.document[INCLUDES]
        index = len(events)
        event = {
            "parent": self._include_chain,
            "invocation": marker.get(SOURCE_LINES),
            "source": None,
        }
        events.append(event)
        previous, pending = self._include_chain, self._include_pending
        self._include_chain = (*previous, index)
        self._include_pending = index
        try:
            yield event
        finally:
            self._include_chain, self._include_pending = previous, pending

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
        line = token.map[0] + self._source_shift if token.map else 0
        content[CONTENT] = (
            str(self.document["source"]),
            line,
            token.content,
            cell,
            None,
            None,
            tuple((token.meta or {}).get("tracey_protected", ())),
        )
        with self.current_node_context(content, append=True):
            super().render_inline(token)

    def render_text(self, token: SyntaxTreeNode) -> None:
        kind = (token.meta or {}).get("tracey")
        if kind == "anchor" and self._tracey_translated:
            if token.meta["after_footnote"]:
                self.current_node.append(
                    nodes.inline("", token.content, classes=["tracey-invalid"])
                )
            else:
                self.current_node.append(marker(token.content, self.sphinx_env.config))
        elif kind == "anchor":
            node = nodes.inline("", token.content)
            node[ANCHOR] = (token.content, token.meta["row"], token.meta["column"])
            if token.meta["after_footnote"]:
                node[AFTER_FOOTNOTE] = True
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
        previous, shift, synthetic = (
            self._source_witness,
            self._source_shift,
            self._synthetic_nested,
        )
        pending = self._include_pending
        self._source_shift = 0 if pending is not None else shift
        self._synthetic_nested = False
        self._source_witness = (
            None
            if inline
            else self._witness(
                text, lineno + 1 + self._source_shift, nested=pending is None
            )
        )
        # Native colon-fence dispatch injects an artificial leading newline
        # before a nested fence, changing its parser line origin by one.
        if not inline and not self._source_witness and synthetic and pending is None:
            corrected = self._witness(text, lineno + shift, nested=True)
            if corrected:
                self._source_shift -= 1
                self._source_witness = corrected
        if pending is not None and not inline:
            self.document[INCLUDES][pending]["source"] = self._source_witness
            self._include_pending = None
        try:
            super().nested_render_text(
                text, lineno, inline, temp_root_node, heading_offset
            )
            if self._list_table is not None and not inline:
                for root in parent.children:
                    if not isinstance(root, nodes.bullet_list):
                        continue
                    for row in root.children:
                        if (
                            not isinstance(row, nodes.list_item)
                            or SOURCE_LINES not in row
                        ):
                            continue
                        for child in row.findall(nodes.Element):
                            child.setdefault("tracey_row_witnesses", {})[
                                self._list_table
                            ] = row[SOURCE_LINES]
        finally:
            self._source_witness, self._source_shift, self._synthetic_nested = (
                previous,
                shift,
                synthetic,
            )
            self._include_pending = pending
        if not inline:
            attach_grid_markers(parent, markdown_grid_marker)

    def render_fence(self, token: SyntaxTreeNode) -> None:
        from myst_parser.mdit_to_docutils.base import token_line

        from .resources import DIAGRAM, diagram_format

        parent = self.current_node
        start = len(parent.children)
        with self._include(token) as event:
            super().render_fence(token)
            if event is not None and event["source"] is None:
                event["source"] = self._literal_source(parent.children[start:], token)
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
            previous = self._synthetic_nested
            self._synthetic_nested = token.content.startswith(
                ":::"
            ) and token.info.strip().startswith("{")
            try:
                with self._include(token) as event:
                    super().render_colon_fence(token)
                    if event is not None and event["source"] is None:
                        event["source"] = self._literal_source(
                            parent.children[start:], token
                        )
            finally:
                self._synthetic_nested = previous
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
        from .adapters import blocked_dbm_snapshot, observe_templates

        if name == "datatemplate:dbm":
            from myst_parser.parsers.directives import MarkupError, parse_directive_text

            # Use native argument/option parsing before invoking the loader.
            # Malformed directives retain their normal native diagnostics.
            try:
                from sphinxcontrib.datatemplates.domain import DataTemplateDomain

                parsed = parse_directive_text(
                    DataTemplateDomain.directives["dbm"],
                    first_line,
                    content,
                    line=position if block_text is not None else None,
                    additional_options=additional_options,
                )
            except (ImportError, MarkupError):
                pass
            else:
                problem = blocked_dbm_snapshot(
                    self,
                    parsed.arguments,
                    parsed.options,
                    self.document["source"],
                    position,
                )
                if problem is not None:
                    self._last_generated_origin = None
                    return [problem]

        previous_list = self._list_table
        list_id = id(content) if name == "list-table" else previous_list
        self._list_table = list_id
        try:
            with observe_templates(self, name) as loaded:
                result = super().run_directive(
                    name,
                    first_line,
                    content,
                    position,
                    additional_options,
                    # MyST 4 does not accept block_text; MyST 5 supplies it
                    # for native source fences. Preserve the observed value
                    # when available without inventing provenance otherwise.
                    **({"block_text": block_text} if block_text is not None else {}),
                )
        finally:
            self._list_table = previous_list
        if name == "list-table":
            for root in result:
                for row in root.findall(nodes.row):
                    witnesses = {
                        n.get("tracey_row_witnesses", {}).get(list_id)
                        for n in row.findall(nodes.Element)
                    } - {None}
                    if len(witnesses) == 1:
                        row[SOURCE_LINES] = witnesses.pop()
                        row[SOURCE_CONTEXT] = self._include_chain
                    for n in row.findall(nodes.Element):
                        n.get("tracey_row_witnesses", {}).pop(list_id, None)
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

            self._last_generated_origin = map_generated(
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
        """Substitutions must not generate items or references (REQ-036)."""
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
