"""Experimental fixed REQ dialect. Only load in the disposable fixture."""

import json
import re
from pathlib import Path

from docutils import nodes
from myst_parser.parsers import sphinx_ as myst
from sphinx import addnodes
from sphinx.transforms import SphinxTransform
from sphinx.util import logging

pattern = re.compile(r"#(?:\{(REQ-[0-9]+)\}|(REQ-[0-9]+)(?![\w-]))")


def rule(state, silent):
    i = state.pos
    if state.linkLevel or (i and re.match(r"[\w#]", state.src[i - 1])):
        return False
    m = pattern.match(state.src, i)
    if not m:
        return False
    if not silent:
        token = state.push("trace", "", 0)
        token.content = m[1] or m[2]
        token.meta = {"definition": bool(m[1]), "column": i}
    state.pos = m.end()
    return True


class Renderer(myst.SphinxRenderer):
    def render_trace(self, token):
        key = token.content
        if token.meta["definition"]:
            node = nodes.inline("", key, classes=["definition"])
        else:
            node = addnodes.pending_xref(
                "",
                nodes.inline("", key),
                refdomain="std",
                reftype="ref",
                reftarget=key.lower(),
                refexplicit=True,
            )
        self.current_node += node


class Parser(myst.MystParser):
    def parse(self, inputstring, document):
        document["occurrences"] = []
        document.settings.env.temp_data["trace_occurrences"] = document["occurrences"]
        md = myst.create_md_parser(document.settings.env.myst_config, Renderer)
        md.inline.ruler.before("text", "trace", rule)
        md.options["document"] = document
        md.render(inputstring)


def collect(app, doctree):
    env = app.env
    keys = []
    for node in list(doctree.findall(nodes.inline)):
        if "definition" not in node["classes"]:
            continue
        key = node.astext().lower()
        target = node
        ancestor = node.parent
        while ancestor:
            if isinstance(ancestor, nodes.title):
                target = ancestor.parent
                break
            if isinstance(ancestor, nodes.row):
                target = ancestor
                break
            ancestor = ancestor.parent
        if key in doctree.nameids or key in keys:
            logging.getLogger(__name__).warning("collision %s", key)
            continue
        keys.append(key)
        if app.builder.format == "latex" and not isinstance(target, nodes.section):
            target = nodes.target("", ids=[key])
            node.parent.insert(node.parent.index(node), target)
        if not target["ids"]:
            target["ids"].append(key)
        target["names"].append(key)
        doctree.ids[target["ids"][0]] = target
        doctree.nameids[key] = target["ids"][0]
        doctree.nametypes[key] = True
    env.trace[env.docname] = keys
    path = Path(app.outdir) / (env.docname + ".tree")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doctree.pformat())
    path.with_suffix(".includes.json").write_text(json.dumps(doctree["occurrences"]))


def included(app, relative, parent, content):
    from positions import ranges

    raw = (Path(app.srcdir) / relative).read_bytes()
    records = app.env.temp_data["trace_occurrences"]
    records.append([app.env.docname, str(relative), len(records), ranges(raw)])


def purge(app, env, name):
    env.trace.pop(name, None)


def merge(app, env, names, other):
    env.trace.update({k: other.trace[k] for k in names})


def init(app):
    if not hasattr(app.env, "trace"):
        app.env.trace = {}


def updated(app, env):
    (Path(app.outdir) / "model.json").write_text(json.dumps(env.trace, sort_keys=True))
    return sorted(env.found_docs)


def view(app, tree, name):
    for p in tree.findall(nodes.paragraph):
        if p.astext() == "VIEW":
            p.replace_self(
                nodes.paragraph(
                    "",
                    app.config.vocabulary
                    + " "
                    + ", ".join(
                        sorted(k for keys in app.env.trace.values() for k in keys)
                    ),
                )
            )


def setup(app):
    app.add_source_parser(Parser, override=True)
    app.add_transform(Targets)
    app.add_config_value("vocabulary", "Items", "env")
    for event, fn in [
        ("builder-inited", init),
        ("include-read", included),
        ("env-purge-doc", purge),
        ("env-merge-info", merge),
        ("env-updated", updated),
        ("doctree-resolved", view),
    ]:
        app.connect(event, fn, priority=100)
    return {"parallel_read_safe": True, "parallel_write_safe": True}


class Targets(SphinxTransform):
    default_priority = 700

    def apply(self, **kwargs):
        collect(self.app, self.document)
