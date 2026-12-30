"""The allocation command edits exactly the pending tokens."""

from __future__ import annotations

import os
import random
import re
import stat
import sys

import pytest

from sphinx_tracey import allocation, cli
from sphinx_tracey.locking import LockTimeout, file_lock


def run(site, *args):
    return cli.main(["allocate", str(site.src), *args])


def test_numbers(site, capsys):
    """TST-11 (REQ-008, REQ-009, REQ-010, REQ-011): next number, width and delimiters."""
    site.index("""\
        # Title

        ^REQ-009 Completed, see REQ_CAM-41 and REQ-020

        ^REQ-0 New

        ^REQ:0000 Wider

        ^NEW.00 First

        ^REQ-CAM000 Compound

        ^REQ_CAM_7 Existing

        ^LOGIN Singleton
        """)
    assert run(site) == 0
    text = site.read().decode()
    assert [line.split()[0] for line in text.splitlines() if line.startswith("^")] == [
        "^REQ-009",
        "^REQ-021",
        "^REQ:0022",
        "^NEW.01",
        "^REQ-CAM042",
        "^REQ_CAM_7",
        "^LOGIN",
    ]
    assert "index.md:5:1: REQ-0 -> REQ-021" in capsys.readouterr().out
    assert run(site) == 0
    assert "No pending numbers." in capsys.readouterr().out
    assert site.read().decode() == text


@pytest.mark.parametrize("newline", ["\n", "\r\n"])
@pytest.mark.parametrize("bom", [b"", b"\xef\xbb\xbf"])
def test_exact_bytes(site, newline, bom):
    """TST-12 (REQ-011, REQ-013, REQ-036): only the token changes."""
    text = """\
# Tïtle ^DOC-0

日本語 `^REQ-000` text
trailing ^REQ-000\t

>  - ü ^REQ-000 *x*
>
>    ^REQ-000 deep

| a \\| b | ID |
|---|---|
| é \\| `^REQ-000` | ü ^REQ-000 |

:::{admonition} Tïtle ^REQ-000
^REQ-000 inner
:::

```{code-block} text
:caption: Caption ^REQ-000

^REQ-000
```

Term ^REQ-000
: ^REQ-000 Definition

## ^REQ-000 Heading ##

Setext ^REQ-000
===

```{include} a/part.inc
```

last ^REQ-000"""
    text = text.replace("- ü ^REQ-000", "- ü").replace("\n", newline)
    site.put("index.md", bom + text.encode())
    site.put("a/part.inc", "^REQ-000 ä\n")
    before = site.snapshot()
    assert run(site, "--dry-run") == 0
    assert site.snapshot() == before
    assert run(site) == 0
    # The order is the path, then the position: a/part.inc is the first file.
    assert site.read("a/part.inc") == "^REQ-001 ä\n".encode()
    expected, number = text.replace("^DOC-0", "^DOC-1"), 1
    protected = ("`^REQ-000`", f"{newline}{newline}^REQ-000{newline}```")
    for index, literal in enumerate(protected):
        expected = expected.replace(literal, f"<{index}>")
    while "^REQ-000" in expected:
        number += 1
        expected = expected.replace("^REQ-000", f"^REQ-{number:03d}", 1)
    for index, literal in enumerate(protected):
        expected = expected.replace(f"<{index}>", literal)
    assert site.read() == bom + expected.encode()
    assert number == 12


def test_footnote_labels_request_no_allocation(site):
    """TST-07, TST-12 (REQ-002, REQ-011, REQ-023): native labels stay as authored."""
    text = "# T\n\nNote [^REQ-000]\n\n^REQ-000 Item\n\n[^REQ-000]: ^REQ-000 Text\n"
    site.index(text)
    assert run(site) == 0
    assert site.read().decode() == (
        "# T\n\nNote [^REQ-000]\n\n^REQ-001 Item\n\n[^REQ-000]: ^REQ-002 Text\n"
    )


def test_anchor_after_footnote_blocks_the_allocation(site):
    """TST-07, TST-13 (REQ-013): a lost request is reported before any write."""
    text = b"# T\n\n^REQ-000 Item\n\nText[^1]^REQ-000\n\n[^1]: Note\n"
    site.put("index.md", text)
    assert run(site) != 0
    assert site.read() == text


def test_batches_are_deterministic(site):
    """TST-12 (REQ-011): the order of discovery is irrelevant."""
    site.index("# T\n\n```{toctree}\nb\na\nsub/c\n```\n\n^REQ-000 x\n")
    for name in ("sub/c", "b", "a"):
        site.put(f"{name}.md", f"# {name}\n\n^REQ-000 x\n\n^REQ-000 y\n")
    unrelated = site.put("z.md", "---\norphan: true\n---\n# Z\n\n^REQ-001 done\n")
    before = unrelated.stat().st_mtime_ns
    assert run(site) == 0
    assert unrelated.stat().st_mtime_ns == before
    found = {
        n: site.read(f"{n}.md").decode().count("^REQ-") for n in ("a", "b", "sub/c")
    }
    assert set(found.values()) == {2}
    assert "^REQ-002 x\n\n^REQ-003 y" in site.read("a.md").decode()
    assert "^REQ-004 x\n\n^REQ-005 y" in site.read("b.md").decode()
    assert "^REQ-006 x" in site.read("index.md").decode()
    assert "^REQ-007 x\n\n^REQ-008 y" in site.read("sub/c.md").decode()


def test_simultaneous_requests(site, capsys):
    """TST-11, TST-12 (REQ-008, REQ-009, REQ-010, REQ-011): one batch for everything.

    Identical pending tokens are independent requests. The batch covers several
    blocks, files, families, delimiters and widths, reserved numbers, and
    numbers that grow by a digit.
    """
    site.index("""\
        # T

        ```{toctree}
        a
        ```

        ^REQ-9 done, needs REQ-11

        ^REQ-0 first

        ^REQ-0 second

        | ID | Text |
        |---|---|
        | ^REQ-0 | row |
        | ^TC-0 | row |
        | ^TC_00 | row |

        - ^NEW-0 item
          - ^NEW-0 item
        """)
    site.put("a.md", "# A ^DOC-0\n\n^REQ.0 x\n\n^TC-98 x\n\n^SYS-99 x\n\n^SYS-00 x\n")
    assert run(site) == 0
    assert capsys.readouterr().out.splitlines() == [
        "a.md:1:5: DOC-0 -> DOC-1",
        "a.md:3:1: REQ.0 -> REQ.12",
        "a.md:9:1: SYS-00 -> SYS-100",
        "index.md:9:1: REQ-0 -> REQ-13",
        "index.md:11:1: REQ-0 -> REQ-14",
        "index.md:15:3: REQ-0 -> REQ-15",
        "index.md:16:3: TC-0 -> TC-99",
        "index.md:17:3: TC_00 -> TC_100",
        "index.md:19:3: NEW-0 -> NEW-1",
        "index.md:20:5: NEW-0 -> NEW-2",
    ]
    before = site.snapshot()
    assert run(site) == 0
    assert site.snapshot() == before
    # Two requests in the same block compete for one element.
    site.put("a.md", "# A\n\n^REQ-0 x ^REQ-0\n")
    assert run(site) == 1
    assert "multiple_definitions" in capsys.readouterr().err


@pytest.mark.parametrize(
    "problem",
    [
        "^REQ- x",
        "^A-1 x\n\n^A-1 y",
        "^A-1 x\n\n^A_1 y",
        "x ^A-1 y",
        "```{include} part.inc\n```\n\n```{include} part.inc\n```",
    ],
)
def test_unsafe_baselines_are_refused(site, capsys, problem):
    """TST-13 (REQ-002, REQ-013): validate everything before the first write."""
    site.put("part.inc", "^INC-000 x\n")
    site.index(f"# T\n\n^REQ-000 x\n\n{problem}\n")
    before = site.snapshot()
    assert run(site) == 1
    assert "nothing was changed" in capsys.readouterr().err
    assert site.snapshot() == before


def test_live_workflow_converges(site):
    """TST-13 (REQ-012, REQ-013): saving, allocating and building alternate."""
    cache = site.base / "live"
    for expected in ("^REQ-001", "^REQ-002", "^REQ-003"):
        text = site.read().decode() if (site.src / "index.md").exists() else "# T\n"
        site.index(f"{text}\n^REQ-000 x\n")
        assert run(site, "-d", str(cache)) == 0
        assert expected in site.read().decode()
        before = site.snapshot()
        assert run(site, "-d", str(cache)) == 0
        assert site.snapshot() == before
        assert site.build(strict=True).statuscode == 0


def test_pending_requests_in_ordinary_builds(site):
    """TST-13 (REQ-012): builds are read-only and warn."""
    site.index("# T\n\n^REQ-000 x\n")
    result = site.build(strict=True)
    assert result.statuscode == 1 and result.codes == ["3:pending_allocation"]
    assert '<span class="tracey-pending">[REQ-000]</span>' in result.body()


def test_lock(site, monkeypatch):
    """TST-13 (REQ-013): cooperating writers exclude each other."""
    path = site.base / "lock"
    with file_lock(path), pytest.raises(LockTimeout), file_lock(path, timeout=0.2):
        pass
    with file_lock(path, timeout=0):
        pass


@pytest.fixture
def plan(site):
    site.index("# T\n\n```{toctree}\nb\n```\n\n^REQ-000 x\n")
    site.put("b.md", "# B\n\n^REQ-000 x\n")
    return site


def test_concurrent_change(plan, monkeypatch, capsys):
    """TST-13 (REQ-013): a change after reading aborts before any write."""
    original = cli.apply

    def interfere(*args):
        plan.put("index.md", plan.read() + b"\nedited\n")
        return original(*args)

    monkeypatch.setattr(cli, "apply", interfere)
    assert run(plan) == 1
    assert "changed while it was read" in capsys.readouterr().err
    assert b"^REQ-000" in plan.read("b.md") and b"edited" in plan.read()


def test_partial_write_is_reported(plan, monkeypatch, capsys):
    """TST-13 (REQ-013): no claim of atomicity across files."""
    replace = os.replace

    def fail(source, target):
        if str(target).endswith("index.md"):
            raise PermissionError("locked")
        replace(source, target)

    monkeypatch.setattr(allocation.os, "replace", fail)
    assert run(plan) == 1
    error = capsys.readouterr().err
    assert (
        "tracey.allocation_write_failed" in error
        and "b.md" in error.partition("completed")[2]
    )
    assert b"^REQ-001" in plan.read("b.md") and b"^REQ-000" in plan.read()
    assert not list(plan.src.glob(".tracey*"))
    monkeypatch.undo()
    assert run(plan) == 0
    assert b"^REQ-002" in plan.read()


@pytest.mark.skipif(os.name == "nt", reason="needs symbolic links and modes")
def test_links_and_modes(site, capsys, tmp_path):
    """TST-13 (REQ-013): links are kept, but not followed out of the project."""
    outside = tmp_path / "outside.md"
    outside.write_text("# O\n\n^REQ-000 x\n")
    (site.src / "real.txt").write_text("# R\n\n^REQ-000 x\n")
    (site.src / "real.txt").chmod(0o640)
    (site.src / "link.md").symlink_to("real.txt")
    site.index("# T\n\n```{toctree}\nlink\n```\n")
    assert run(site) == 0
    assert (site.src / "link.md").is_symlink()
    assert "^REQ-001" in (site.src / "real.txt").read_text()
    assert stat.S_IMODE((site.src / "real.txt").stat().st_mode) == 0o640
    (site.src / "evil.md").symlink_to(outside)
    assert run(site) == 1
    assert "is outside of" in capsys.readouterr().err
    assert "^REQ-000" in outside.read_text()


@pytest.mark.skipif(os.name == "nt", reason="needs symbolic links")
def test_dry_run_rejects_outside_project(site, tmp_path, capsys):
    """TST-13 (REQ-012, REQ-013): dry-run validates the same target paths."""
    outside = tmp_path / "outside.md"
    outside.write_bytes(b"# Outside\n\n^REQ-000 Outside\n")
    (site.src / "alias.md").symlink_to(outside)
    site.index("# T\n\n```{toctree}\nalias\n```\n\n^REQ-000 Inside\n")
    before = site.snapshot()
    assert run(site, "--dry-run") == 1
    assert "is outside of" in capsys.readouterr().err
    assert site.snapshot() == before


@pytest.mark.parametrize("dry_run", [False, True])
def test_snapshot_validation_in_both_modes(site, monkeypatch, capsys, dry_run):
    """TST-13 (REQ-013): stale snapshots cannot produce a successful plan."""
    site.index("# T\n\n^REQ-000 x\n")
    original = cli.plan

    def interfere(*args, **kwargs):
        assignments = original(*args, **kwargs)
        site.put("index.md", site.read() + b"\nchanged\n")
        return assignments

    monkeypatch.setattr(cli, "plan", interfere)
    assert run(site, *(["--dry-run"] if dry_run else [])) == 1
    assert "changed while it was read" in capsys.readouterr().err
    assert b"^REQ-000" in site.read()


@pytest.mark.parametrize("dry_run", [False, True])
@pytest.mark.parametrize(
    "path, content, incorporation",
    [
        ("refs.md", "# References\n\nREQ-007\n", "```{toctree}\nrefs\n```"),
        ("refs.inc", "REQ-007\n", "```{include} refs.inc\n```"),
        (
            "refs.csv",
            "Reference\nREQ-007\n",
            "```{csv-table}\n:file: refs.csv\n:header-rows: 1\n```",
        ),
        (
            "refs.svg",
            '<svg xmlns="http://www.w3.org/2000/svg"><text>REQ-007</text></svg>',
            "```{image} refs.svg\n```",
        ),
    ],
)
def test_reference_only_sources_are_snapshotted(
    site, monkeypatch, capsys, dry_run, path, content, incorporation
):
    """TST-13 (REQ-009, REQ-013): edits to reserved slots invalidate plans."""
    site.put(path, content)
    site.index(f"# T\n\n^REQ-001 Existing\n\n^REQ-000 Pending\n\n{incorporation}\n")
    original = cli.plan

    def interfere(*args, **kwargs):
        assignments = original(*args, **kwargs)
        assert [assignment.id for assignment in assignments] == ["REQ-008"]
        site.put(path, content.replace("REQ-007", "REQ-008"))
        return assignments

    monkeypatch.setattr(cli, "plan", interfere)
    before = site.read()
    assert run(site, *(["--dry-run"] if dry_run else [])) == 1
    assert "changed while it was read" in capsys.readouterr().err
    assert site.read() == before


@pytest.mark.parametrize("dry_run", [False, True])
@pytest.mark.parametrize("path", ["data.json", "_templates/fragment.j2"])
def test_template_inputs_are_snapshotted(site, monkeypatch, capsys, dry_run, path):
    """TST-13 (REQ-013, REQ-050): generated slots depend on read-only sources."""
    site.conf(
        'extensions += ["sphinxcontrib.datatemplates"]\ntemplates_path = ["_templates"]'
    )
    site.put("data.json", '{"target":"REQ-007"}')
    site.put("_templates/fragment.j2", "{{ data.target }}\n")
    site.put("_templates/main.j2", '{% include "fragment.j2" %}')
    site.index("""\
        # Title

        ^REQ-001 Existing

        ^REQ-000 Pending

        ```{datatemplate:json} data.json
        :template: main.j2
        ```
        """)
    original = cli.plan

    def interfere(*args, **kwargs):
        assignments = original(*args, **kwargs)
        assert [assignment.id for assignment in assignments] == ["REQ-008"]
        site.put(path, '{"target":"REQ-008"}' if path == "data.json" else "REQ-008\n")
        return assignments

    monkeypatch.setattr(cli, "plan", interfere)
    before = site.read()
    assert run(site, *(["--dry-run"] if dry_run else [])) == 1
    assert "changed while it was read" in capsys.readouterr().err
    assert site.read() == before


@pytest.mark.skipif(os.name == "nt", reason="needs symbolic links")
def test_physical_path_order(site, capsys):
    """TST-12 (REQ-011): physical names, not symlink aliases, determine order."""
    site.put("z.inc", "# Alias\n\n^REQ-000 Last\n")
    (site.src / "a.md").symlink_to("z.inc")
    site.index("# T\n\n```{toctree}\na\n```\n\n^REQ-000 First\n")
    assert run(site, "--dry-run") == 0
    assert "index.md:7:1: REQ-000 -> REQ-001" in capsys.readouterr().out
    assert run(site) == 0
    assert b"^REQ-001 First" in site.read()
    assert b"^REQ-002 Last" in site.read("z.inc")
    assert (site.src / "a.md").is_symlink()


FRAGMENTS = [
    "^REQ-000",
    "^REQ-001",
    "^A-0",
    "REQ-001",
    "REQ-7",
    "`^REQ-000`",
    "\\^REQ-000",
    "**",
    "*",
    "_",
    "~~",
    "`",
    "|",
    "\n",
    "\n\n",
    "\n- ",
    "\n  - ",
    "\n> ",
    "\n# ",
    "\n## ",
    "\n```\n",
    "\n```{note}\n",
    "\n:::{admonition} T ^X-0\n",
    "\n:::\n",
    "text ",
    " ",
    "\u00e9",
    "$",
    "$$\n",
    "[",
    "](x)",
    "[^1]",
    "\n[^1]: ",
    "<b>",
    "</b>",
    "<!--",
    "-->",
    "{{ a }}",
    "{ref}`x`",
    "\n| a | b |\n|---|---|\n| ^REQ-000 | x |\n",
    "\n: ",
    "Verifies REQ-001, REQ-7\n",
    "\t",
    "^^",
    "^",
    "\\",
    "&#94;",
    "\r\n",
    "%",
    "---\n",
    "\n1. ",
    "[[",
    "]]",
    "/",
    "(a)=\n",
]


def test_random_documents(make_site):
    """TST-07, TST-12, TST-13 (REQ-002, REQ-011, REQ-013): no crash, no stray edit."""
    allocated = 0
    for seed in range(60):
        source = random.Random(seed)
        data = (
            "# T\n\n" + "".join(source.choices(FRAGMENTS, k=source.randint(5, 60)))
        ).encode()
        site = make_site(str(seed))
        site.put("index.md", data)
        site.build()
        if run(site):
            assert site.read() == data, seed
            continue
        result = site.read()
        numbers = re.compile(rb"\^(REQ-|A-|X-)[0-9]+")
        assert numbers.sub(rb"\1", result) == numbers.sub(rb"\1", data), seed
        assert run(site) == 0 and site.read() == result, seed
        allocated += result != data
    assert allocated > 5


def test_usage_errors(site, capsys):
    """TST-13 (REQ-012)."""
    site.index("# T\n")
    assert run(site, "-D", "x") == 2
    assert run(site, "-c", str(site.base)) == 2
    assert "error" in capsys.readouterr().err


def test_entry_point(site):
    """TST-29 (REQ-012, REQ-038): the command works in a separate process."""
    import subprocess

    site.index("# T\n\n^REQ-000 x\n")
    subprocess.run(
        [sys.executable, "-m", "sphinx_tracey.cli", "allocate", str(site.src)],
        check=True,
        capture_output=True,
    )
    assert b"^REQ-001" in site.read()


@pytest.mark.parametrize("occupied_by_reference", [False, True])
@pytest.mark.parametrize("mode", ["write", "dry-run", "live"])
def test_numerical_exhaustion_rejects_batch(site, capsys, occupied_by_reference, mode):
    """TST-11, TST-13 (REQ-010, REQ-013): exhaustion never modifies sources."""
    limit = "ZREQ-" + "9" * 18
    occupied = (
        f"^ZREQ-1 Existing; see {limit}"
        if occupied_by_reference
        else f"^{limit} Existing"
    )
    site.index(f"# T\n\n```{{toctree}}\na\n```\n\n{occupied}\n\n^ZREQ-0 Pending\n")
    other = site.put("a.md", "# A\n\n^AREQ-0 Pending\n")
    before = site.snapshot()
    mtimes = {path: path.stat().st_mtime_ns for path in [other, site.src / "index.md"]}
    args = {
        "write": [],
        "dry-run": ["--dry-run"],
        "live": ["-d", str(site.base / "live")],
    }[mode]
    assert run(site, *args) == 1
    assert "tracey.allocation_exhausted" in capsys.readouterr().err
    assert site.snapshot() == before
    assert all(path.stat().st_mtime_ns == mtime for path, mtime in mtimes.items())


def test_final_slot_and_batch_exhaustion(site, capsys):
    """TST-11, TST-13 (REQ-010, REQ-013): final slot and competing requests."""
    before_limit = "REQ-" + "9" * 17 + "8"
    limit = "REQ-" + "9" * 18
    site.index(f"# T\n\n^{before_limit} Existing\n\n^REQ-0 First\n\n^REQ-0 Second\n")
    before = site.snapshot()
    assert run(site) == 1
    assert "tracey.allocation_exhausted" in capsys.readouterr().err
    assert site.snapshot() == before
    site.index(f"# T\n\n^{before_limit} Existing\n\n^REQ-0 First\n")
    assert run(site) == 0
    assert f"^{limit} First" in site.read().decode()
    assert site.build(strict=True).statuscode == 0
