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
