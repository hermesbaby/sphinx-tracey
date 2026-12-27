"""Builder-independent direct and multi-hop analysis (REQ-062; DD-24–DD-26)."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

from .relationships import GENERIC, parse_family
from .syntax import parse_identifier
from .tif import identity

Identity = tuple[str, str]


class AnalysisError(ValueError):
    """Invalid query or criterion."""


def ref(key: Identity) -> dict:
    return {"project": key[0], "id": key[1]}


@dataclass(frozen=True)
class Selection:
    """Different filters intersect; values within each filter are alternatives."""

    families: tuple[str, ...] = ()
    ids: tuple[str, ...] = ()
    projects: tuple[str, ...] = ()

    def select(self, artifacts: set[Identity]) -> set[Identity]:
        try:
            families = {parse_family(value) for value in self.families}
        except ValueError as exc:
            raise AnalysisError(str(exc)) from exc
        for id_ in self.ids:
            parsed = parse_identifier(id_)
            if parsed is None or parsed.pending:
                raise AnalysisError(f"invalid identifier {id_!r}")
        return {
            (project, id_)
            for project, id_ in artifacts
            if (not self.projects or project in self.projects)
            and (not self.ids or id_ in self.ids)
            and (not families or parse_identifier(id_).family in families)
        }


@dataclass(frozen=True)
class Query:
    source: Selection = Selection()
    target: Selection = Selection()
    types: tuple[str, ...] = ()
    direction: str = "forward"
    max_depth: int = 1
    projects: tuple[str, ...] = ()


class Analysis:
    """Inspect one immutable model, without fetching or deriving authored facts."""

    def __init__(self, model: dict):
        self.model = model
        self.artifacts = {identity(a["identity"]) for a in model["artifacts"]}
        self.types = {t["key"] for t in model["relationshipTypes"]}
        self.edges = {
            (identity(e["source"]), e["type"], identity(e["target"])): e
            for e in model["relationships"]
        }

    def query(self, query: Query) -> dict:
        if query.direction not in ("forward", "backward", "both"):
            raise AnalysisError("direction must be forward, backward or both")
        if query.max_depth < 0:
            raise AnalysisError("maximum depth must be nonnegative")
        from .relationship_vocabulary import LANGUAGE_PACKS

        known = self.types | set(LANGUAGE_PACKS["en"]) | {GENERIC}
        if unknown := set(query.types) - known:
            raise AnalysisError(
                f"unknown relationship type(s): {', '.join(sorted(unknown))}"
            )
        vertices = {
            k for k in self.artifacts if not query.projects or k[0] in query.projects
        }
        source = query.source.select(vertices)
        target = query.target.select(vertices)
        adjacency = defaultdict(list)
        incident = set()
        for edge in self.model["relationships"]:
            a, b = identity(edge["source"]), identity(edge["target"])
            type_ = edge["type"]
            if (
                a not in vertices
                or b not in vertices
                or (query.types and type_ not in query.types)
            ):
                continue
            incident.update((a, b))
            if query.direction in ("forward", "both"):
                adjacency[a].append((b, type_, a, b, "forward"))
            if query.direction in ("backward", "both"):
                adjacency[b].append((a, type_, a, b, "backward"))
        for arcs in adjacency.values():
            arcs.sort()
        paths = []
        covered = set()
        for start in sorted(source):
            previous = {start: None}
            queue = deque([(start, 0)])
            while queue:
                current, depth = queue.popleft()
                if query.max_depth and depth >= query.max_depth:
                    continue
                for end, type_, a, b, direction in adjacency[current]:
                    if end in previous:
                        continue
                    previous[end] = (current, type_, a, b, direction)
                    queue.append((end, depth + 1))
            for end in sorted((set(previous) & target) - {start}):
                covered.add(start)
                steps = []
                step = end
                while step != start:
                    current, type_, a, b, direction = previous[step]
                    steps.append(
                        {
                            "source": ref(a),
                            "type": type_,
                            "target": ref(b),
                            "direction": direction,
                            "evidence": [
                                dict(e) for e in self.edges[a, type_, b]["evidence"]
                            ],
                        }
                    )
                    step = current
                paths.append(
                    {"source": ref(start), "target": ref(end), "steps": steps[::-1]}
                )
        complete = (
            self.model["validity"] == "valid"
            and self.model["purpose"] == "export"
            and self.model["selection"]["complete"]
            and self.model["selection"]["kind"] == "project"
        )
        return {
            "schemaVersion": "1.0",
            "status": "complete" if complete else "unknown",
            "validity": self.model["validity"],
            "numerator": len(covered),
            "denominator": len(source),
            "targetCount": len(target),
            "coverage": 100 * len(covered) / len(source) if source else None,
            "source": [ref(k) for k in sorted(source)],
            "target": [ref(k) for k in sorted(target)],
            "covered": [ref(k) for k in sorted(covered)],
            "uncovered": [ref(k) for k in sorted(source - covered)],
            "orphans": [ref(k) for k in sorted(source - incident)],
            "paths": paths,
        }


def assess(result: dict, minimum: Decimal) -> str:
    """Compare exact counts rather than rounded displayed percentages."""
    if not minimum.is_finite() or not 0 <= minimum <= 100:
        raise AnalysisError(
            "minimum coverage must be a finite percentage from 0 to 100"
        )
    if (
        result["status"] != "complete"
        or not result["denominator"]
        or not result["targetCount"]
    ):
        return "unknown"
    return (
        "pass"
        if Fraction(100 * result["numerator"], result["denominator"])
        >= Fraction(minimum)
        else "fail"
    )
