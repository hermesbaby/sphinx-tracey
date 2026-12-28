"""Clean, incremental and parallel builds are equivalent."""

from __future__ import annotations

import os

import pytest

PAGES = {
    "index.md": "# Index\n\nREQ-001 and TC-001 and REQ-003\n\n```{toctree}\n:glob:\n*\n```\n\n"
    "```{tracey-index}\n:columns: id, title, document, incoming\n```\n\n"
    "```{tracey-next-id}\n```\n",
    "a.md": "# A\n\n^REQ-001 One, see REQ-003\n\n```{include} part.inc\n```\n",
    "b.md": "# B\n\n## Test ^TC-001\n\nVerifies REQ-001 and REQ-002.\n",
    "c.md": "# C\n\nNothing\n",
    "d.md": "# D\n\nword LOGIN REQ-001\n",
    "part.inc": "^REQ-002 Two\n",
}

EDITS = {
    "define": lambda s: s.put("c.md", "# C\n\n^REQ-003 Three\n"),
    "define singleton": lambda s: s.put("c.md", "# C\n\n^LOGIN Three\n"),
    "delete definition": lambda s: s.put("a.md", "# A\n\nNothing\n"),
    "rename": lambda s: s.put("a.md", "# A\n\n^REQ-004 One\n"),
    "duplicate": lambda s: s.put("c.md", "# C\n\n^REQ-001 Copy\n"),
    "retitle": lambda s: s.put("a.md", "# New title\n\n^REQ-001 Other text\n"),
    "malformed": lambda s: s.put("a.md", "# A\n\n^REQ-001- One\n"),
    "move": lambda s: (s.put("a.md", "# A\n"), s.put("c.md", "# C\n\n^REQ-001 One\n")),
    "delete document": lambda s: (s.src / "a.md").unlink(),
    "add document": lambda s: s.put("e.md", "# E\n\n^REQ-005 Five, see REQ-001\n"),
    "rename document": lambda s: (s.src / "a.md").rename(s.src / "z.md"),
    "include": lambda s: s.put("part.inc", "^REQ-003 Two\n"),
    "relationship": lambda s: s.put("b.md", "# B\n\n## Test ^TC-001\n\nSee REQ-001.\n"),
    "vocabulary": lambda s: s.conf(
        'tracey_relationships = {"checks": {"forward": ["and"]}}\ntracey_id_format = "({id})"'
    ),
    "constraints": lambda s: s.conf(
        'tracey_constraints = [{"family": "REQ", "type": "verifies", "min": 2}]'
    ),
    "nothing": lambda s: None,
}


@pytest.fixture
def corpus(site):
    for name, text in PAGES.items():
        site.put(name, text)
    return site


@pytest.mark.parametrize("edit", EDITS)
def test_incremental(corpus, edit):
    """TST-27, TST-28 (REQ-025, REQ-036, REQ-037): the same model, warnings and pages."""
    corpus.build()
    corpus.build("tracey")
    before = {p: p.stat().st_mtime_ns for p in corpus.src.rglob("*") if p.is_file()}
    EDITS[edit](corpus)
    for path in corpus.src.rglob("*"):  # beyond the resolution of time stamps
        if path.is_file() and before.get(path) != path.stat().st_mtime_ns:
            os.utime(
                path, ns=(path.stat().st_atime_ns, path.stat().st_mtime_ns + 10**9)
            )
    corpus.equals_clean(corpus.build())
    corpus.equals_clean(corpus.build("tracey"), "tracey")


def test_only_affected_pages_are_written(corpus):
    """TST-28 (REQ-037)."""
    corpus.build()
    corpus.put("c.md", "# C\n\n^REQ-003 Three\n")
    pages = {
        n: corpus.base / "out/html" / f"{n}.html" for n in ("index", "a", "b", "c", "d")
    }
    before = {n: p.stat().st_mtime_ns for n, p in pages.items()}
    corpus.build()
    assert {n for n, p in pages.items() if p.stat().st_mtime_ns != before[n]} == {
        "index",
        "a",
        "c",
    }


@pytest.mark.skipif(os.name == "nt", reason="Sphinx builds serially on Windows")
def test_parallel(corpus):
    """TST-28 (REQ-037): workers contribute the same facts."""
    for number in range(20):
        corpus.put(
            f"p{number}.md", f"# P\n\n^PAR-{number + 1:03d} text REQ-001 PAR-{number}\n"
        )
    parallel = corpus.build(name="parallel", jobs=3)
    corpus.equals_clean(parallel)
    corpus.put("a.md", "# A\n\n^REQ-001 Changed\n")
    for number in range(8):
        corpus.put(f"p{number}.md", f"# P\n\n^PAR-{number + 1:03d} new REQ-001\n")
    corpus.equals_clean(corpus.build(name="parallel", jobs=3))
