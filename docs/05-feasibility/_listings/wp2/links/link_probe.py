"""EXP-03: manually selected native nodes, not a Tracey parser."""

from docutils import nodes
from sphinx import addnodes
from sphinx.errors import ExtensionError
from sphinx.util.nodes import make_refnode

TARGETS = {
    "UpperTarget": ("REQ-001", "index"),
    "LowerTarget": ("req-001", "other"),
    "RowTarget": ("REQ-002", "index"),
    "HeadingTarget": ("REQ-003", "index"),
}


def anchor(identifier):
    return "trace-" + identifier.encode().hex()


def collect(app, doctree):
    document = app.env.docname
    for node in list(
        doctree.findall(lambda n: isinstance(n, (nodes.paragraph, nodes.title)))
    ):
        marker = node.astext()
        if marker not in TARGETS or TARGETS[marker][1] != document:
            continue
        identifier, _ = TARGETS[marker]
        dest = anchor(identifier)
        if dest in doctree.ids:
            raise ExtensionError(f"duplicate anchor {dest}")
        target = nodes.target("", "", ids=[dest])
        doctree.note_explicit_target(target)
        if isinstance(node, nodes.title):
            node.parent.insert(node.parent.index(node) + 1, target)
        else:
            node.insert(0, target)
        node[-1] = nodes.Text(f"[{identifier}]")


def collect_links(app, doctree):
    for node in list(doctree.findall(nodes.paragraph)):
        if not node.astext().startswith("See "):
            continue
        node.children[:] = []
        node += nodes.Text("See ")
        for marker, (identifier, _targetdoc) in TARGETS.items():
            pending = addnodes.pending_xref(
                "",
                refdomain="",
                reftype="trace-probe",
                reftarget=marker,
                refdoc=app.env.docname,
                refexplicit=True,
                refwarn=True,
            )
            pending += nodes.inline("", identifier)
            node += pending
            node += nodes.Text(" ")


def resolve(app, env, node, contnode):
    if node.get("reftype") != "trace-probe":
        return None
    identifier, targetdoc = TARGETS[node["reftarget"]]
    return make_refnode(
        app.builder, node["refdoc"], targetdoc, anchor(identifier), contnode, identifier
    )


def setup(app):
    app.connect("doctree-read", collect)
    app.connect("doctree-read", collect_links)
    app.connect("missing-reference", resolve)
