"""Experimental, read-only MyST parser observation; not production Tracey."""
from __future__ import annotations
import re
from pathlib import Path
from docutils import nodes
from myst_parser.parsers import sphinx_ as myst
from markdown_it.rules_inline import text as text_rule
from markdown_it.rules_inline.emphasis import tokenize as emphasis_rule
from myst_parser.config.main import TopmatterReadError, merge_file_level, read_topmatter
from myst_parser.warnings_ import create_warning

# Deliberately bounded probe grammar: maximal contiguous candidate and provisional
# numeric-only safeguard. Terminal punctuation is stripped ONLY for bare refs.
CANDIDATE = re.compile(r"(?<![\w^])(?:\^+[A-Za-z0-9_:.\-/]+|[A-Za-z0-9]+[A-Za-z0-9_:.\-/]*)")
VALID = re.compile(r"[A-Za-z0-9]+(?:[-_.:][A-Za-z0-9]+)*\Z")
# These are explicit probe masks, not complete implementations of these syntaxes.
MASK = re.compile(r"!?\[\[.*?\]\]|\[\^[^\]\n]+\]|~~.*?~~|<([A-Za-z][\w-]*)\b[^>]*>.*?</\1>|https?://[^\s]+", re.S)
KNOWN = {"REQ-001", "REQ-002", "REQ-042", "REQ_003", "REQ-000", "REQ-010", "AUTH"}

def candidates(src, plain):
    protected = {i for m in MASK.finditer(src) for i in range(*m.span())}
    result = []
    for m in CANDIDATE.finditer(src):
        raw = m.group()
        define = raw.startswith("^")
        value = raw[1:] if define else raw.rstrip(".:")
        end = m.start() + len(value) + int(define)
        if not value or any(i not in plain or i in protected for i in range(m.start(), end)):
            continue
        if not define and m.start() and src[m.start()-1] in "^\\/":
            continue
        valid = bool(VALID.fullmatch(value)) and any(ch.isalpha() for ch in value)
        if define:
            result.append(dict(token=raw, start=m.start(), end=m.end(),
                               kind="definition" if valid else "malformed"))
        elif valid and (value in KNOWN or re.fullmatch(r"REQ[-_.:]\d+",value)):
            result.append(dict(token=value,start=m.start(),end=end,kind="reference"))
    return result

def install_observer(md):
    active = None
    def track(rule):
        def wrapper(state, silent):
            start = state.pos
            ok = rule(state, silent)
            if ok and not silent and active is not None and state.tokens is active[0] and not state.linkLevel:
                active[1].update(range(start, state.pos))
            return ok
        return wrapper
    # Observe consumed ordinary text and isolated underscore delimiters. Never
    # consume a candidate ourselves; native parser rules still choose the result.
    md.inline.ruler.at("text", track(text_rule))
    md.inline.ruler.at("emphasis", track(emphasis_rule))
    def fallback(state, silent):
        if not silent and active is not None and state.tokens is active[0] and not state.linkLevel:
            active[1].add(state.pos)
        return False
    md.inline.ruler.push("tracey_observe_fallback", fallback)

    def inline(state):
        nonlocal active
        for token in state.tokens:
            if token.type != "inline":
                continue
            if token.children is None:
                token.children = []
            active = (token.children, set())
            try:
                state.md.inline.parse(token.content, state.md, state.env, token.children)
                token.meta["probe_candidates"] = candidates(token.content, active[1])
            finally:
                active = None
    md.core.ruler.at("inline", inline)

class Renderer(myst.SphinxRenderer):
    _generated_depth = 0

    def render_substitution(self, token, inline):
        self._generated_depth += 1
        try:
            return super().render_substitution(token, inline)
        finally:
            self._generated_depth -= 1

    def render_inline(self, token):
        if not self._generated_depth and token.meta.get("probe_candidates"):
            self.current_node.setdefault("probe", []).append({
                "content":token.content, "map":token.map,
                "source":self.document["source"],
                "candidates":token.meta["probe_candidates"]})
        # Test that observational metadata does not change native rendering.
        super().render_inline(token)

class Parser(myst.MystParser):
    def parse(self, inputstring, document):
        # Match the pinned MyST 5.2 parse implementation, including per-file overrides.
        config = document.settings.env.myst_config
        try:
            topmatter = read_topmatter(inputstring)
        except TopmatterReadError:
            pass
        else:
            if topmatter:
                config = merge_file_level(config, topmatter, lambda wtype,msg:
                    create_warning(document,msg,wtype,line=1,append_to=document))
        parser = myst.create_md_parser(config, Renderer)
        install_observer(parser)
        parser.options["document"] = document
        parser.render(inputstring)

def setup(app):
    app.add_source_parser(Parser, override=True)
    return {"version":"0", "parallel_read_safe":False, "parallel_write_safe":False}
