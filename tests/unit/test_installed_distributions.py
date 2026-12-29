"""Independent controls for the installed-distribution smoke verifier."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "check_distributions",
    Path(__file__).resolve().parents[2] / "tools" / "check_installed_distributions.py",
)
assert SPEC is not None and SPEC.loader is not None
smoke = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(smoke)


def test_distributions_must_be_exact_pair(tmp_path):
    """TST-29, TST-30 (REQ-038, REQ-039): no missing or extra candidate artifacts."""
    wheel = tmp_path / "sphinx_tracey-0.1.dev1-py3-none-any.whl"
    sdist = tmp_path / "sphinx_tracey-0.1.dev1.tar.gz"
    wheel.touch()
    with pytest.raises(ValueError):
        smoke.distributions(tmp_path)
    sdist.touch()
    assert smoke.distributions(tmp_path) == (wheel, sdist)
    (tmp_path / ".gitignore").write_text("*", encoding="utf-8")
    assert smoke.distributions(tmp_path) == (wheel, sdist)
    (tmp_path / "extra.whl").touch()
    with pytest.raises(ValueError):
        smoke.distributions(tmp_path)


def test_html_has_exact_case_sensitive_anchor_and_link():
    """TST-29 (REQ-038): semantic smoke check cannot pass on lowercased destinations."""
    required = '<p id="SMK-001"><a href="#SMK-001">SMK-001</a></p>'
    smoke.check_html(required)
    with pytest.raises(AssertionError):
        smoke.check_html(required.lower())
    with pytest.raises(AssertionError):
        smoke.check_html('<p id="SMK-001">SMK-001</p>')


def test_index_checks_actual_authored_byte_witnesses():
    """TST-29 (REQ-038, REQ-055): reject incorrect bytes and relationship direction."""
    import hashlib

    source = smoke.EXPECTED.encode()
    ids = ("SMK-001", "SMK-002", "CHECK-001")

    def item(identifier):
        literal = ("^" + identifier).encode()
        return {
            "identity": {"id": identifier},
            "marker": {
                "kind": "range",
                "source": "src",
                "region": {
                    "byteOffset": source.index(literal),
                    "byteLength": len(literal),
                },
            },
        }

    model = {
        "validity": "valid",
        "selection": {"complete": True},
        "diagnostics": [],
        "pending": [],
        "items": [item(identifier) for identifier in ids],
        "sources": [{"id": "src", "sha256": hashlib.sha256(source).hexdigest()}],
        "relationships": [
            {
                "source": {"id": "CHECK-001"},
                "type": "verifies",
                "target": {"id": "SMK-001"},
            }
        ],
    }
    smoke.check_index(model, source)
    model["items"][0]["marker"]["region"]["byteOffset"] += 1
    with pytest.raises(AssertionError):
        smoke.check_index(model, source)
    model["items"][0]["marker"]["region"]["byteOffset"] -= 1
    model["relationships"][0]["source"], model["relationships"][0]["target"] = (
        model["relationships"][0]["target"],
        model["relationships"][0]["source"],
    )
    with pytest.raises(AssertionError):
        smoke.check_index(model, source)


def test_windows_system_directory_accepts_actual_environment_key_case():
    """TST-29 (REQ-038): Windows Python normalizes environment keys to uppercase."""
    assert smoke.windows_system_directory({"SYSTEMROOT": "C:/Windows"}) == Path(
        "C:/Windows/System32"
    )
    assert smoke.windows_system_directory({"SystemRoot": "C:/Windows"}) == Path(
        "C:/Windows/System32"
    )
    with pytest.raises(ValueError):
        smoke.windows_system_directory({})
