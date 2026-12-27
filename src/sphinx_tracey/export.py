"""Machine-readable export of the model (REQ-025, DD-10)."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from sphinx.builders import Builder

from .diagnostics import ERROR, Location
from .model import Definition, Generated, Model, PhysicalRange, Resource

#: Increment when a consumer has to adapt.
SCHEMA_VERSION = 1


def _location(location: Location | None) -> dict[str, Any] | None:
    if location is None:
        return None
    return {
        "path": location.path,
        "line": location.line or None,
        "column": (location.column or None) if location.line else None,
    }


def _resource(resource: Resource | None, offset: int) -> dict[str, Any]:
    if resource is None:
        return {}
    return {
        "resource": {
            "path": resource.path,
            "sha256": resource.digest,
            "locator": resource.locator,
            "text_offset": offset,
            "placement": _location(resource.placement),
            "ordinal": resource.ordinal,
            "document": resource.document,
        }
    }


def _generated(generated: Generated | None) -> dict[str, Any]:
    if generated is None:
        return {}
    return {
        "generated": {
            "directive": generated.directive,
            "invocation": _location(generated.invocation),
            "data": generated.data,
            "template": generated.template,
            "templates": list(generated.templates),
        }
    }


def _range(value: PhysicalRange | None) -> dict[str, Any] | None:
    if value is None:
        return None
    return {
        "path": value.path,
        "sha256": value.sha256,
        "encoding": value.encoding,
        **(
            {"placements": [_range(r) for r in value.placements]}
            if value.placements
            else {}
        ),
        "region": {
            "startLine": value.start_line,
            "startColumn": value.start_column,
            "endLine": value.end_line,
            "endColumn": value.end_column,
            "byteOffset": value.span.start,
            "byteLength": value.span.end - value.span.start,
        },
    }


def _definition(item: Definition) -> dict[str, Any]:
    return {
        "document": item.docname,
        "anchor": item.anchor or None,
        "location": _location(item.location),
        "placement": item.placement,
        "markerRange": _range(item.marker_range),
        "scope": {
            "kind": item.kind,
            "line": item.scope_line,
            "status": item.scope_status,
            "fragments": [_range(r) for r in item.scope_ranges],
            **(
                {"unavailableFragments": list(item.scope_unavailable)}
                if item.scope_unavailable
                else {}
            ),
        },
        **_generated(item.generated),
    }


def export_model(model: Model, project: str) -> dict[str, Any]:
    """Return the model as plain data in a deterministic order.

    ``valid`` is false if errors affected the semantics; the model then
    contains only the unaffected part.
    """
    artifacts = []
    for artifact in model.artifacts.values():
        identifier = artifact.identifier
        entry: dict[str, Any] = {
            "id": artifact.id,
            "family": list(identifier.family.segments),
            "number": identifier.number,
            "title": artifact.title,
            "parent": artifact.parent,
        }
        if artifact.definition:
            entry |= _definition(artifact.definition)
        else:
            external = artifact.external
            entry |= {
                "project": external.project,
                "branch": external.branch,
                "uri": external.uri,
                "scope": {"kind": external.kind, "line": None},
            }
        artifacts.append(entry)
    return {
        "schema_version": SCHEMA_VERSION,
        "project": project,
        "valid": not (
            model.unsafe or any(d.severity == ERROR for d in model.diagnostics)
        ),
        "artifacts": artifacts,
        "sourceProvenance": model.source_provenance,
        "pending": [{"id": item.id, **_definition(item)} for item in model.pending],
        "occurrences": [
            {
                "target": item.target,
                "status": item.status,
                "owner": item.owner,
                "relationship": item.relationship,
                "sourceRange": _range(item.physical_range),
                "document": item.docname,
                "location": _location(item.location),
                **_resource(item.resource, item.location.column),
                **_generated(item.generated),
            }
            for item in model.occurrences
        ],
        "relationships": [
            {
                "source": edge.source,
                "type": edge.type,
                "target": edge.target,
                "evidence": [
                    {
                        "location": _location(e.location),
                        "phrase": e.phrase or None,
                        "direction": e.direction,
                        **(
                            {
                                "declaringProject": e.declaring_project,
                                "revisionId": e.revision,
                                "occurrence": e.remote_occurrence,
                            }
                            if e.declaring_project
                            else {}
                        ),
                        **(
                            {"subject_location": _location(e.subject_location)}
                            if e.subject_location is not None
                            else {}
                        ),
                        **(
                            {"header_location": _location(e.header_location)}
                            if e.header_location is not None
                            else {}
                        ),
                        "sourceRange": _range(e.physical_range),
                        **_resource(e.resource, e.location.column if e.location else 0),
                        **_generated(e.generated),
                    }
                    for e in evidence
                ],
            }
            for edge, evidence in model.edges.items()
        ],
        "diagnostics": [
            {
                "code": f"tracey.{item.code}",
                "severity": item.severity,
                "message": item.message,
                "location": _location(item.location),
                "related": [_location(related) for related in item.related],
            }
            for item in model.diagnostics
        ],
    }


def dumps(data: Any) -> str:
    """Serialize with a stable layout."""
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


class ModelBuilder(Builder):
    """Write ``tracey.json`` and nothing else: ``sphinx-build -b tracey``."""

    name = "tracey"
    format = ""
    epilog = (
        "The traceability models are in %(outdir)s/project.tracey.json and tracey.json."
    )
    allow_parallel = True

    def get_outdated_docs(self) -> Iterator[str]:
        yield from self.env.found_docs

    def get_target_uri(self, docname: str, typ: str | None = None) -> str:
        return ""

    def prepare_writing(self, docnames: set[str]) -> None:
        pass

    def write_doc(self, docname: str, doctree: Any) -> None:
        pass

    def write_documents(self, docnames: Any) -> None:
        """The model needs no rendered documents."""

    def finish(self) -> None:
        model = self.env.get_domain("tracey").model
        path = Path(self.outdir, "tracey.json")
        path.write_text(
            dumps(export_model(model, self.config.project)),
            encoding="utf-8",
            newline="\n",
        )

        from .tif import dumps as tif_dumps
        from .tif_export import export_tif

        options = self.config.tracey_tif_documents
        documents = [name.strip() for name in options.split(",") if name.strip()]
        result = export_tif(
            self.app, model, content=self.config.tracey_tif_content, documents=documents
        )
        Path(self.outdir, "project.tracey.json").write_text(
            tif_dumps(result), encoding="utf-8", newline="\n"
        )
