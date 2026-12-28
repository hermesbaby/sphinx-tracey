"""Independent analysis of project-qualified identities (TST-49)."""

from decimal import Decimal

import pytest

from sphinx_tracey.analysis import Analysis, Query, Selection, assess


def trace_item(project, text):
    return {
        "identity": {"project": project, "id": text},
        "scope": {"kind": "paragraph"},
    }


def edge(source, target, type_):
    return {
        "source": {"project": source[0], "id": source[1]},
        "target": {"project": target[0], "id": target[1]},
        "type": type_,
        "evidence": [],
    }


@pytest.fixture
def graph():
    a, b, c, d, e = (
        ("P", "REQ-001"),
        ("P", "SW-001"),
        ("Q", "TC-001"),
        ("P", "SW-002"),
        ("P", "REQ-002"),
    )
    return {
        "project": {"id": "P"},
        "selection": {"complete": True, "kind": "project"},
        "validity": "valid",
        "purpose": "export",
        "items": [trace_item(*k) for k in (a, b, c, d, e, ("Q", "REQ-001"))],
        "relationships": [
            edge(b, a, "satisfies"),
            edge(d, a, "satisfies"),
            edge(c, d, "verifies"),
            edge(c, b, "verifies"),
            edge(a, b, "see"),
            edge(b, a, "see"),
        ],
        "relationshipTypes": [{"key": t} for t in ("satisfies", "verifies", "see")],
        "diagnostics": [],
    }


def test_forward_backward_and_shortest(graph):
    """TST-49 (REQ-062): one deterministic canonical path, cycle-safe."""
    engine = Analysis(graph)
    query = Query(
        Selection(families=("REQ",), projects=("P",)),
        Selection(families=("TC",)),
        types=("satisfies", "verifies"),
        direction="backward",
        max_depth=2,
    )
    result = engine.query(query)
    assert (result["numerator"], result["denominator"]) == (1, 2)
    assert result["uncovered"] == [{"project": "P", "id": "REQ-002"}]
    path = result["paths"][0]
    assert [s["type"] for s in path["steps"]] == ["satisfies", "verifies"]
    assert path["steps"][0]["source"]["id"] == "SW-001"
    assert all(s["direction"] == "backward" for s in path["steps"])
    assert (
        engine.query(Query(query.source, query.target, query.types, "backward", 1))[
            "numerator"
        ]
        == 0
    )
    assert (
        engine.query(Query(query.target, query.source, query.types, "forward", 0))[
            "numerator"
        ]
        == 1
    )
    assert (
        engine.query(Query(query.source, query.target, query.types, "both", 0, ("P",)))[
            "numerator"
        ]
        == 0
    )


def test_cycle_and_quality(graph):
    """TST-49 (REQ-062): exact gates, unknown evidence and no reflexive coverage."""
    engine = Analysis(graph)
    query = Query(
        Selection(ids=("REQ-001",), projects=("P",)),
        Selection(ids=("REQ-001",), projects=("P",)),
        types=("see",),
        direction="both",
        max_depth=0,
    )
    assert engine.query(query)["numerator"] == 0
    query = Query(
        Selection(families=("REQ",), projects=("P",)),
        Selection(families=("TC",)),
        direction="backward",
        max_depth=0,
    )
    result = engine.query(query)
    assert assess(result, Decimal("50")) == "pass"
    assert assess(result, Decimal("50.00001")) == "fail"
    assert (
        assess(
            engine.query(Query(Selection(ids=("MISSING",)), query.target)), Decimal("0")
        )
        == "unknown"
    )
    graph["selection"]["complete"] = False
    assert assess(Analysis(graph).query(query), Decimal("0")) == "unknown"
    assert {x["id"] for x in result["orphans"]} == {"REQ-002"}
