"""Hold the project model in the Sphinx environment (DD-09, DD-13)."""

from __future__ import annotations

import hashlib
import os
from collections.abc import Iterable, Iterator, Sequence
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sphinx.domains import Domain, ObjType
from sphinx.util import logging

from .diagnostics import ERROR, Diagnostic
from .model import DocumentData, External, Model
from .registry import Constraint, build_model
from .relationships import ConfigurationError, Vocabulary

if TYPE_CHECKING:
    from docutils import nodes
    from sphinx.application import Sphinx

logger = logging.getLogger("sphinx_tracey")

#: Items of these kinds have an authored title for native references.
_TITLED = frozenset({"document", "section", "figure", "table", "listing"})


class TraceyDomain(Domain):
    """Per-document facts and the model derived from them.

    The facts live in the environment, so that Sphinx purges, merges and
    pickles them. The model is derived again in every build (REQ-037).
    """

    name = "tracey"
    label = "Traceability"
    object_types = {"item": ObjType("item")}
    initial_data = {"documents": {}, "fingerprints": {}, "labels": {}}
    #: Increment when the stored data change.
    data_version = 14

    app: Sphinx
    model: Model | None = None
    external: Sequence[External] = ()
    source_snapshots: tuple[tuple[str, str], ...] = ()

    @property
    def documents(self) -> dict[str, DocumentData]:
        return self.data["documents"]

    @cached_property
    def vocabulary(self) -> Vocabulary:
        return self.app._tracey_vocabulary

    @cached_property
    def constraints(self) -> list[Constraint]:
        return [Constraint.create(spec) for spec in self.env.config.tracey_constraints]

    # Native domain interface

    def clear_doc(self, docname: str) -> None:
        self.documents.pop(docname, None)

    def merge_domaindata(
        self, docnames: Iterable[str], otherdata: dict[str, Any]
    ) -> None:
        for docname in docnames:
            if docname in otherdata["documents"]:
                self.documents[docname] = otherdata["documents"][docname]

    def resolve_any_xref(
        self,
        env: Any,
        fromdocname: str,
        builder: Any,
        target: str,
        node: Any,
        contnode: nodes.Element,
    ) -> list[tuple[str, nodes.reference]]:
        """Leave native references alone; there are native labels for them."""
        return []

    def get_objects(self) -> Iterator[tuple[str, str, str, str, str, int]]:
        """Offer the items to the search and the inventory of Sphinx."""
        for text, trace_item in (self.model.items if self.model else {}).items():
            if trace_item.definition:
                item = trace_item.definition
                yield text, text, "item", item.docname, item.anchor, 1

    # Model

    def update(self, diagnostics: Iterable[Diagnostic] = ()) -> list[str]:
        """Derive the model; return the documents that must be written again.

        *diagnostics* are findings that do not come from the documents.
        """
        from .resources import incorporate

        effective = incorporate(self.documents, Path(self.env.srcdir), self.env)
        self.source_snapshots = tuple(
            item for document in effective.values() for item in document.sources.items()
        )
        inventory = getattr(getattr(self, "app", None), "_tracey_inventory", None)
        imported = (
            [s.tif for s in inventory.selected.values() if s.tif is not None]
            if inventory
            else []
        )
        self.model = build_model(
            effective,
            self.vocabulary,
            self.external,
            self.constraints,
            imported,
            self.env.config.project,
        )
        from .provenance import source_versions

        self.model.source_provenance = source_versions(
            Path(self.env.srcdir), self.source_snapshots
        )
        self.model.diagnostics += diagnostics
        self.register_labels()
        self.model.diagnostics.sort(key=lambda d: d.sort_key)
        for diagnostic in self.model.diagnostics:
            self.log(diagnostic)
        from .localization import translation_diagnostics

        for diagnostic in translation_diagnostics(self.documents, self.model, self.env):
            self.log(diagnostic)
        from .views import check_report

        self._report_analysis = None
        for document in self.documents.values():
            for options, location in document.report_checks:
                check_report(self, options, location)
        return self.outdated()

    def log(self, diagnostic: Diagnostic) -> None:
        """Report natively, so that -W and suppress_warnings work (REQ-021)."""
        location = None
        if diagnostic.location:
            path = os.path.normpath(
                os.path.join(self.env.srcdir, diagnostic.location.path)
            )
            location = str(diagnostic.location._replace(path=path))
        log = logger.error if diagnostic.severity == ERROR else logger.warning
        log(
            "%s",
            diagnostic.text,
            type="tracey",
            subtype=diagnostic.code,
            location=location,
        )

    def register_labels(self) -> None:
        """Offer items to native roles such as ``{ref}`` (REQ-023)."""
        standard = self.env.get_domain("std")
        labels, anonymous = standard.data["labels"], standard.data["anonlabels"]
        for name, target in self.data["labels"].items():
            if anonymous.get(name) == target:
                anonymous.pop(name)
                labels.pop(name, None)
        registered: dict[str, tuple[str, str]] = {}
        by_name: dict[str, list[str]] = {}
        for text, trace_item in self.model.items.items():
            if trace_item.definition:
                by_name.setdefault(text.lower(), []).append(text)
        for name, texts in by_name.items():
            if name in anonymous or name in labels:
                docname = (anonymous.get(name) or labels[name])[0]
                for text in texts:
                    self.model.diagnostics.append(
                        Diagnostic(
                            "anchor_collision",
                            f"{text} collides with the native label {name!r} in document "
                            f"{docname!r}",
                            self.model.items[text].definition.location,
                        )
                    )
            elif len(texts) == 1:
                # Native labels ignore case. IDs that differ only by case are
                # available to Tracey references but not to native ones.
                trace_item = self.model.items[texts[0]]
                item = trace_item.definition
                title = (
                    trace_item.title
                    if item.kind in _TITLED and trace_item.title
                    else texts[0]
                )
                registered[name] = anonymous[name] = (item.docname, item.anchor)
                labels[name] = (item.docname, item.anchor, title)
        self.data["labels"] = registered

    def outdated(self) -> list[str]:
        """Compare what each document renders from the model (REQ-037)."""
        model = self.model
        targets = {}
        for text, trace_item in model.items.items():
            item, external = trace_item.definition, trace_item.external
            targets[text] = (
                (item.docname, item.anchor, trace_item.title)
                if item
                else (external.uri, external.project, trace_item.title)
            )
        used: dict[str, set[object]] = {}
        for occurrence in model.occurrences:
            used.setdefault(occurrence.docname, set()).add(
                (occurrence.target, occurrence.status, targets.get(occurrence.target))
            )
        everything = ""
        if any(document.views for document in self.documents.values()):
            everything = repr(
                (
                    sorted(targets.items()),
                    list(model.edges),
                    [o for o in model.occurrences if o.resource is not None],
                    sorted(self.env.titles),
                    [
                        self.env.titles[name].astext()
                        for name in sorted(self.env.titles)
                    ],
                    sorted((str(k), max(v)) for k, v in model.slots.items()),
                )
            )
        analysis_fingerprint = ""
        if any(document.analysis_view for document in self.documents.values()):
            from .tif import TIFError, dumps
            from .views import report_analysis

            try:
                # The complete evidence and presentation snapshot, except
                # execution-local metadata, affects these generated views.
                snapshot = report_analysis(self).model
                analysis_fingerprint = dumps(
                    {key: value for key, value in snapshot.items() if key != "build"}
                )
            except TIFError as exc:
                analysis_fingerprint = str(exc)
        fingerprints = {}
        for docname, document in self.documents.items():
            content = repr(sorted(used.get(docname, ()), key=repr))
            if document.views:
                content += everything
            if document.analysis_view:
                content += analysis_fingerprint
            fingerprints[docname] = hashlib.sha256(content.encode()).hexdigest()
        previous, self.data["fingerprints"] = self.data["fingerprints"], fingerprints
        return sorted(
            name for name, value in fingerprints.items() if previous.get(name) != value
        )


__all__ = ["ConfigurationError", "TraceyDomain", "logger"]
