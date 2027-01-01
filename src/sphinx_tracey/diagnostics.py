"""Stable diagnostic codes and their default severity (REQ-021)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import NamedTuple

WARNING, ERROR = "warning", "error"

SEVERITY: dict[str, str] = {
    "malformed_definition": WARNING,
    "misplaced_anchor": WARNING,
    "stray_identifier": WARNING,
    "multiple_definitions": ERROR,
    "ambiguous_scope": ERROR,
    "duplicate_id": ERROR,
    "duplicate_number": ERROR,
    "anchor_collision": ERROR,
    "undefined_reference": WARNING,
    "potential_typo": WARNING,
    "similar_definition": WARNING,
    "similar_family": WARNING,
    "pending_allocation": WARNING,
    "allocation_exhausted": ERROR,
    "allocation_conflict": ERROR,
    "allocation_write_failed": ERROR,
    "relationship_conflict": ERROR,
    "missing_subject": ERROR,
    "ambiguous_predicate": ERROR,
    "invalid_relationship_cell": ERROR,
    "unsupported_context": ERROR,
    "repeated_definition": ERROR,
    "inventory_unavailable": WARNING,
    "inventory_stale": WARNING,
    "inventory_authentication": WARNING,
    "missing_destination": WARNING,
    "translation_identifier": WARNING,
    "report_coverage": WARNING,
    "inventory_conflict": ERROR,
    "invalid_configuration": ERROR,
    "constraint_violation": WARNING,
    "empty_constraint": WARNING,
}

#: Definitions are incomplete or contradictory: neither allocate numbers
#: (REQ-013) nor publish a snapshot (REQ-033) on this basis.
UNSAFE = frozenset(
    {
        "malformed_definition",
        "misplaced_anchor",
        "stray_identifier",
        "multiple_definitions",
        "ambiguous_scope",
        "duplicate_id",
        "duplicate_number",
        "unsupported_context",
        "repeated_definition",
        "inventory_conflict",
        "invalid_configuration",
    }
)


class Location(NamedTuple):
    """A one-based position in an authored file."""

    path: str
    line: int
    column: int = 0

    def __str__(self) -> str:
        column = f":{self.column}" if self.column else ""
        return f"{self.path}:{self.line}{column}"


@dataclass(frozen=True, slots=True)
class Diagnostic:
    """A finding for the author."""

    code: str
    message: str
    location: Location | None = None
    related: tuple[Location, ...] = field(default=())
    #: Only constraints configure their severity (REQ-027).
    severity_override: str | None = None

    @property
    def severity(self) -> str:
        return self.severity_override or SEVERITY[self.code]

    @property
    def text(self) -> str:
        """The message including the related locations."""
        if not self.related:
            return self.message
        return f"{self.message} (see {', '.join(map(str, self.related))})"

    @property
    def sort_key(self) -> tuple[object, ...]:
        return (self.location or Location("", 0), self.code, self.message)
