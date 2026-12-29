"""Coordinate explicitly configured Git inventory inputs (REQ-068, ADR-023)."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from .diagnostics import Diagnostic
from .git import SourceContext
from .inventory import Repository, Snapshot, Synchronizer
from .inventory_config import InventoryPlan, direct_index, input_identity
from .published_index import DirectIndex

if TYPE_CHECKING:
    from sphinx.application import Sphinx


class Federation:
    """Read independent snapshots; only the designated child may publish."""

    def __init__(self, plan: InventoryPlan, project: str, context, language: str):
        self.plan = plan
        self.language = language
        self.inputs = {
            locator: DirectIndex(locator, project, context, language=language)
            if direct_index(locator)
            else Synchronizer(
                locator, project, context, Repository(locator), language=language
            )
            for locator in plan.consume
        }
        self.diagnostics: list[Diagnostic] = []
        self.selected: dict[str, Snapshot] = {}
        self.selection_records: dict[str, dict] = {}
        self.input_records: list[dict] = []

    @classmethod
    def create(cls, app: Sphinx) -> Federation:
        plan = app._tracey_inventory_plan
        return cls(
            plan,
            str(app.config.project),
            SourceContext.discover(Path(app.srcdir)) if plan.consume else None,
            app.config.language or "en",
        )

    @property
    def federated(self) -> bool:
        # The scalar and equivalent publication-only mapping retain the former
        # single-inventory policy, including offline local allocation previews.
        return bool(self.inputs) and (
            self.plan.publish is None
            or len(self.inputs) > 1
            or any(
                child.repository and child.repository.ref
                for child in self.inputs.values()
            )
        )

    def load(self):
        self.diagnostics = []
        self.selected = {}
        self.selection_records = {}
        self.input_records = []
        candidates = defaultdict(list)
        for locator, child in self.inputs.items():
            child.load()
            self.diagnostics.extend(child.diagnostics)
            witness = input_identity(locator)
            record = {
                "id": witness,
                "status": child.status,
                "publish": locator == self.plan.publish,
            }
            if child.repository and child.repository.ref:
                record["ref"] = child.repository.ref
            if getattr(child, "content_sha256", None):
                record["contentSha256"] = child.content_sha256
            if child.revision:
                record["revisionId"] = child.revision
            if (
                child.repository
                and child.repository.branch
                and child.status == "current"
            ):
                record["branch"] = child.repository.branch
            self.input_records.append(record)
            for project, snapshot in child.selected.items():
                candidates[project].append((witness, child.status, snapshot, None))
            for project, failure in child.selection_records.items():
                candidates[project].append((witness, child.status, None, failure))
        self.input_records.sort(key=lambda item: item["id"])
        result = []
        for project, entries in sorted(candidates.items()):
            witnesses = sorted({entry[0] for entry in entries})
            snapshots = [item[2] for item in entries if item[2] is not None]
            failures = [item[3] for item in entries if item[3] is not None]
            record = {"id": project, "inventoryInputs": witnesses}
            if snapshots and (
                failures or any(not s.equivalent(snapshots[0]) for s in snapshots[1:])
            ):
                record["status"] = "invalid"
                self.diagnostics.append(
                    Diagnostic(
                        "inventory_conflict",
                        f"conflicting selected inventory snapshots for project {project!r}",
                    )
                )
            elif snapshots:
                snapshot = snapshots[0]
                record["status"] = (
                    "selected"
                    if any(item[1] == "current" for item in entries)
                    else "stale"
                )
                self.selected[project] = snapshot
                result.extend(snapshot.for_language(self.language))
            else:
                record["status"] = (
                    "invalid"
                    if any(f["status"] == "invalid" for f in failures)
                    else "unavailable"
                )
                branches = {f.get("branch") for f in failures}
                if len(branches) == 1 and None not in branches:
                    record["branch"] = branches.pop()
            self.selection_records[project] = record
        return result

    def publish(self, app: Sphinx) -> list[Diagnostic]:
        """No publication path exists when configured for consumption alone."""
        if self.plan.publish is None:
            return []
        publisher = self.inputs[self.plan.publish]
        return publisher.publish(app)
