"""Presentation-only auditing around Sphinx's native Locale transform (REQ-051)."""

from collections import Counter

from docutils import nodes
from sphinx import addnodes
from sphinx.transforms import SphinxTransform
from sphinx.util.nodes import extract_messages

from .diagnostics import Diagnostic, Location
from .parser import LITERAL
from .syntax import parse_identifier, scan_references


def source_language(config):
    """Use authored config, not the command-line output language override."""
    if config.tracey_source_language:
        return config.tracey_source_language
    raw = config._raw_config
    # HermesBaby's standard Kconfig retains the authored language even when
    # its CLI overrides presentation through HERMESBABY_LANGUAGE.
    sym = getattr(raw.get("config"), "syms", {}).get("DOC__LANGUAGE")
    return (sym.str_value if sym else raw.get("language")) or "en"


def tokens(node):
    """Inspect native rendered leaves, excluding explicit links and literals."""
    if isinstance(node, nodes.Text):
        yield from (("reference", text) for _, text in scan_references(str(node)))
        return
    if isinstance(
        node,
        (
            nodes.literal,
            nodes.literal_block,
            nodes.raw,
            nodes.reference,
            nodes.image,
            addnodes.pending_xref,
        ),
    ) or node.get(LITERAL):
        return
    if "tracey-invalid" in node.get("classes", []) and node.astext().startswith("^"):
        yield ("marker", node.astext())
        return
    if marker := node.get("tracey_identifier"):
        yield ("marker", marker)
        return
    for child in node.children:
        yield from tokens(child)


class BeforeLocale(SphinxTransform):
    default_priority = 19

    def apply(self, **kwargs):
        self.document["tracey_translation_before"] = [
            (node, Counter(tokens(node))) for node, _ in extract_messages(self.document)
        ]


class AfterLocale(SphinxTransform):
    default_priority = 21

    def apply(self, **kwargs):
        data = self.env.get_domain("tracey").documents.get(self.env.docname)
        before = self.document.attributes.pop("tracey_translation_before", [])
        if data is None:
            return
        for node, original in before:
            if not node.get("translated"):
                continue
            delta = Counter(tokens(node))
            delta.subtract(original)
            data.translation_changes.extend(
                (node.line or 1, role, text, count)
                for (role, text), count in delta.items()
                if count
            )


def translation_diagnostics(documents, model, env):
    known = {text.casefold() for text in model.artifacts}
    families = {
        parsed.prefix.casefold()
        for text in model.artifacts
        if (parsed := parse_identifier(text)) and parsed.number is not None
    }
    for docname, document in sorted(documents.items()):
        for line, role, text, count in document.translation_changes:
            identifier = parse_identifier(text)
            if (
                role != "marker"
                and text.casefold() not in known
                and not (
                    identifier
                    and identifier.number is not None
                    and identifier.prefix.casefold() in families
                )
            ):
                continue
            yield Diagnostic(
                "translation_identifier",
                f"translation {'introduced' if count > 0 else 'omitted'} {role} {text!r} ({abs(count)} occurrence(s)); authored model retained",
                Location(str(env.doc2path(docname, base=False)), line),
            )
