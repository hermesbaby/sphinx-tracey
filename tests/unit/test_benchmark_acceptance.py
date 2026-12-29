"""Numerical and evidence controls for the performance acceptance evaluator."""

from __future__ import annotations

import importlib.util
from copy import deepcopy
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "tracey_benchmark", Path(__file__).resolve().parents[2] / "tools" / "benchmark.py"
)
assert SPEC is not None and SPEC.loader is not None
benchmark = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(benchmark)

CLEAN = "b1a016cc121d52a9fe09c865d7ba1e7b728b68a4b7811d3ff44d6234e056826b"
CHANGED = "b6af02df719a78b1f8080d7e83ea13b69f4ebae6e9f1cd8d86f8542555afa65a"


def report():
    sample = {
        "documents": 1000,
        "items": 10000,
        "references": 30000,
        "native_clean_seconds": 40.0,
        "tracey_clean_seconds": 120.0,
        "unchanged_seconds": 20.0,
        "one_document_changed_seconds": 60.0,
        "stored_facts_bytes": 30 * 1024**2,
        "index_bytes": 32 * 1024**2,
        "semantic_sha256": CLEAN,
        "changed_semantic_sha256": CHANGED,
        "changed_clean_semantic_sha256": CHANGED,
        "diagnostics": {},
    }
    return {
        "platform": "Linux-reference",
        "parallel": 1,
        "samples": [deepcopy(sample) for _ in range(3)],
        "process_peak_rss_bytes": 2 * 1024**3,
    }


def test_exact_limits_pass():
    """TST-31 (REQ-042): exact limits are inclusive."""
    assert benchmark.acceptance_failures(report()) == []


@pytest.mark.parametrize(
    ("key", "bad"),
    [
        ("tracey_clean_seconds", 120.001),
        ("unchanged_seconds", 20.001),
        ("one_document_changed_seconds", 60.001),
        ("native_clean_seconds", 0),
        ("native_clean_seconds", float("nan")),
        ("tracey_clean_seconds", float("inf")),
        ("tracey_clean_seconds", -1),
        ("documents", 999),
        ("items", 9999),
        ("references", 29999),
        ("stored_facts_bytes", 30 * 1024**2 + 1),
        ("index_bytes", 32 * 1024**2 + 1),
        ("semantic_sha256", "wrong"),
        ("changed_semantic_sha256", CLEAN),
        ("changed_clean_semantic_sha256", CLEAN),
        ("diagnostics", {"unexpected": 1}),
    ],
)
def test_invalid_sample_fails(key, bad):
    """TST-31 (REQ-042): regressions or invalid evidence cannot pass."""
    value = report()
    for sample in value["samples"]:
        sample[key] = bad
    assert benchmark.acceptance_failures(value)


@pytest.mark.parametrize(
    ("key", "bad"),
    [
        ("parallel", 4),
        ("platform", "Windows"),
        ("samples", []),
        ("samples", [{}] * 3),
        ("process_peak_rss_bytes", 2 * 1024**3 + 1),
        ("process_peak_rss_bytes", None),
    ],
)
def test_invalid_protocol_fails(key, bad):
    """TST-31 (REQ-042): incomplete protocol and excessive RSS fail."""
    value = report()
    value[key] = bad
    assert benchmark.acceptance_failures(value)


def test_paired_median_and_per_sample_checks():
    """TST-31 (REQ-042): use paired ratios, never median native divided into median Tracey."""
    value = report()
    for sample, native, tracey in zip(
        value["samples"], [10, 40, 100], [35, 40, 320], strict=True
    ):
        sample["native_clean_seconds"] = native
        sample["tracey_clean_seconds"] = tracey
        sample["unchanged_seconds"] = native * 0.3
        sample["one_document_changed_seconds"] = native
    assert benchmark.acceptance_failures(value)
    value = report()
    value["samples"][0]["tracey_clean_seconds"] = 121.0
    assert benchmark.acceptance_failures(value) == []
    value["samples"][0]["index_bytes"] += 1
    assert benchmark.acceptance_failures(value)


def test_missing_observation_fails():
    """TST-31 (REQ-042): a missing edited-clean comparison cannot pass."""
    value = report()
    del value["samples"][1]["changed_clean_semantic_sha256"]
    assert benchmark.acceptance_failures(value)
