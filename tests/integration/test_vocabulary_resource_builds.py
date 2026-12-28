"""WP-14 vocabulary-resource end-to-end checks."""


def test_resources_change_incremental_build(site):
    """TST-51 (REQ-064): removing or editing a resource invalidates cached claims."""
    site.conf('tracey_vocabulary = {"builtin": False, "files": ["vocabulary.yaml"]}')
    site.put("vocabulary.yaml", "relationships: supports\n")
    site.index(
        "# Book\n\n^REQ-1 One\n\n^REQ-2 Two\n\nREQ-1 supports REQ-2.\n\nREQ-1 verifies REQ-2.\n"
    )
    result = site.build(builder="tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert ("REQ-1", "supports", "REQ-2") in result.edges
    assert ("REQ-1", "verifies", "REQ-2") not in result.edges
    site.put("vocabulary.yaml", "relationships: enables\n")
    result = site.build(builder="tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert ("REQ-1", "supports", "REQ-2") not in result.edges


def test_parallel_resources(site):
    """TST-51 (REQ-064): parallel and serial source collection agree."""
    site.conf('tracey_vocabulary = {"inline": "relationships: supports"}')
    site.index("# Book\n\n```{toctree}\na\nb\n```\n")
    site.put("a.md", "# A\n\n^REQ-1 One. Supports REQ-2.\n")
    site.put("b.md", "# B\n\n^REQ-2 Two.\n")
    parallel = site.build("tracey", name="parallel", jobs=2, strict=True)
    assert parallel.statuscode == 0, parallel.warnings
    assert ("REQ-1", "supports", "REQ-2") in parallel.edges
    site.equals_clean(parallel, builder="tracey")


def test_domain_example_claims(site):
    """TST-52 (REQ-065): a copied resource produces one edge for inverse claims."""
    from pathlib import Path

    example = (
        Path(__file__).resolve().parents[2]
        / "examples/vocabularies/medical-device.yaml"
    ).read_text(encoding="utf-8")
    site.put("medical-device.yaml", example)
    site.conf('tracey_vocabulary = {"files": ["medical-device.yaml"]}')
    site.index(
        "# Book\n\n^RCM-001 Measurement control.\n\n"
        "^SWR-001 Measurement requirement.\n\n"
        "SWR-001 realizes risk control RCM-001.\n\n"
        "RCM-001 is realized by requirement SWR-001.\n"
    )
    result = site.build(builder="tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert ("SWR-001", "realizes-control", "RCM-001") in result.edges
    assert ("RCM-001", "realizes-control", "SWR-001") not in result.edges
    site.index(
        "# Book\n\n^RCM-001 Measurement control.\n\n"
        "^SWR-001 Measurement requirement.\n\n"
        "RCM-001 realizes risk control SWR-001.\n"
    )
    rejected = site.build(builder="tracey", strict=True)
    assert rejected.statuscode != 0
    assert ("RCM-001", "realizes-control", "SWR-001") not in rejected.edges
