"""Independent raw-byte witnesses for the provenance collector."""

import hashlib
import subprocess

import pytest


def witness(raw, region, text):
    start = region["byteOffset"]
    end = start + region["byteLength"]
    assert raw[start:end] == text.encode("utf-8")

    # Independent code-point coordinates: CRLF is one physical line break.
    def position(offset):
        prefix = (
            raw[:offset].decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        )
        return (prefix.count("\n") + 1, len(prefix.rsplit("\n", 1)[-1]) + 1)

    assert position(start) == (region["startLine"], region["startColumn"])
    assert position(end) == (region["endLine"], region["endColumn"])


def test_marker_occurrence_and_paragraph_source_bytes(site):
    """TST-43, TST-44 (REQ-055, REQ-056): physical coordinates and scope."""
    raw = (
        b"\xef\xbb\xbf# Title\r\n\r\n"
        + (
            "^REQ-001 Café 😀 e\u0301\ttext.\r\n\r\n"
            "^TST-001 verifies REQ-001.\r\nSecond line REQ-001.\r\n\r\n"
            "Unrelated paragraph.\r\n"
        ).encode()
    )
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    artifacts = {a["id"]: a for a in result.model["artifacts"]}
    for id_, expected in (
        ("REQ-001", "^REQ-001 Café 😀 e\u0301\ttext."),
        ("TST-001", "^TST-001 verifies REQ-001.\r\nSecond line REQ-001."),
    ):
        a = artifacts[id_]
        witness(raw, a["markerRange"]["region"], "^" + id_)
        assert a["scope"]["status"] == "exact"
        (fragment,) = a["scope"]["fragments"]
        witness(raw, fragment["region"], expected)
        assert fragment["sha256"] == hashlib.sha256(raw).hexdigest()
    mentions = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(mentions) == 2
    for o in mentions:
        witness(raw, o["sourceRange"]["region"], "REQ-001")
    (source,) = result.model["sourceProvenance"]
    assert source["state"] == "local"
    assert source["sha256"] == hashlib.sha256(raw).hexdigest()


@pytest.mark.parametrize(
    ("body", "scope"),
    [
        (
            "# ^SEC-001 Heading\n\nBody.\n\n## Nested\n\nChild.\n\n# Other\n\nOutside.",
            "# ^SEC-001 Heading\n\nBody.\n\n## Nested\n\nChild.",
        ),
        (
            "* ^SEC-001 First\n  continuation.\n  * Nested\n* Sibling",
            "* ^SEC-001 First\n  continuation.\n  * Nested",
        ),
        (
            "^SEC-001 Definition\n: Body.\n\nOther\n: Unrelated.",
            "^SEC-001 Definition\n: Body.",
        ),
        (
            "| Left | Right |\n| --- | --- |\n| ^SEC-001 Row | Value |\n| Other | unrelated |",
            "| ^SEC-001 Row | Value |",
        ),
        (
            "~~~text\nprotected content\n~~~\n\n^SEC-001\n\nOther.",
            "~~~text\nprotected content\n~~~",
        ),
    ],
)
def test_structural_scope_slices(site, body, scope):
    """TST-44 (REQ-056): native syntax and detached markers, no sibling capture."""
    if body.startswith("# "):
        raw = (body + "\n").encode()
    else:
        raw = ("# Title\n\n" + body + "\n").encode()
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "SEC-001")
    assert a["scope"]["status"] == "exact"
    (fragment,) = a["scope"]["fragments"]
    witness(raw, fragment["region"], scope)
    witness(raw, a["markerRange"]["region"], "^SEC-001")


def test_git_state_compares_exact_committed_bytes(site):
    """TST-43 (REQ-055): committed, modified and untracked source bytes."""

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(site.base), *args], text=True
        ).strip()

    git("init", "-q")
    git("config", "user.name", "Tracey Test")
    git("config", "user.email", "test@example.invalid")
    git("config", "core.autocrlf", "false")
    site.index("# Title\n\n^REQ-001 Requirement.\n")
    git("add", "source/index.md")
    git("commit", "-qm", "source")
    revision = git("rev-parse", "HEAD")
    first = site.build("tracey", strict=True)
    (source,) = first.model["sourceProvenance"]
    assert source["state"] == "committed"
    assert source["uri"] == "source/index.md"
    assert source["revisionId"] == revision
    site.index("# Title\n\n^REQ-001 Changed.\n")
    git("add", "source/index.md")
    staged = site.build("tracey", strict=True)
    assert staged.model["sourceProvenance"][0]["state"] == "modified"
    site.index("# Title\n\n^REQ-001 Changed again.\n")
    site.put("extra.md", "---\norphan: true\n---\n\n# Extra\n\n^REQ-002 Second.\n")
    second = site.build("tracey", strict=True)
    sources = {s["uri"]: s for s in second.model["sourceProvenance"]}
    assert sources["source/index.md"]["state"] == "modified"
    assert sources["source/extra.md"]["state"] == "untracked"
    site.equals_clean(second, builder="tracey", strict=True)


def test_external_csv_row_range(site):
    """TST-44: CSV row includes quotes, delimiters and original CRLF."""
    csv = b'ID,Description\r\n"^TC-001","first, quoted\r\nsecond"\r\n'
    site.put("table.csv", csv)
    site.index("# Title\n\n```{csv-table}\n:file: table.csv\n:header-rows: 1\n```\n")
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "TC-001")
    assert a["scope"]["status"] == "exact"
    (fragment,) = a["scope"]["fragments"]
    witness(csv, fragment["region"], '"^TC-001","first, quoted\r\nsecond"')
    witness(csv, a["markerRange"]["region"], "^TC-001")


def test_native_rst_paragraph(site):
    """TST-44: observed native rST paragraph retains the authored slice."""
    body = "^REQ-001 Native paragraph."
    raw = ("# Title\n\n```{eval-rst}\n" + body + "\n```\n").encode()
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "REQ-001")
    assert a["scope"]["status"] == "exact"
    witness(raw, a["scope"]["fragments"][0]["region"], body)


def test_include_scope_does_not_claim_outer_directive_as_included_text(site):
    """TST-44: origin of a native included paragraph must not be overwritten."""
    site.put("part.inc", "^REQ-001 Included paragraph.\n")
    site.index("# Title ^SEC-001\n\n```{include} part.inc\n```\n")
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "REQ-001")
    assert a["scope"]["status"] == "exact"
    (included,) = a["scope"]["fragments"]
    assert included["path"] == "part.inc"
    witness(site.read("part.inc"), included["region"], "^REQ-001 Included paragraph.")
    assert a["parent"] == "SEC-001"
    section = next(a for a in result.model["artifacts"] if a["id"] == "SEC-001")
    assert section["scope"]["status"] == "exact"
    assert [f["path"] for f in section["scope"]["fragments"]] == [
        "index.md",
        "part.inc",
    ]


def test_document_scope(site):
    """TST-44: a sole top-level heading defines the whole authored document."""
    raw = b"# Title ^DOC-001\n\nBody.\n\n## Nested\n\nChild.\n"
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "DOC-001")
    assert a["scope"]["status"] == "exact"
    witness(raw, a["scope"]["fragments"][0]["region"], raw.decode().rstrip())


def test_ordered_nested_repeated_includes(site):
    """TST-44: retain invocation order and repeated native inclusion placements."""
    main = (
        "# Title ^DOC-001\n\n^REQ-001 Requirement.\n\n"
        "```{include} part.inc\n```\n\nBetween.\n\n"
        "```{include} part.inc\n```\n\nAfter.\n"
    )
    part = "Included REQ-001.\n\n```{include} nested.inc\n```\n\nEnd part."
    nested = "Nested REQ-001."
    files = {"index.md": main, "part.inc": part, "nested.inc": nested}
    for path, body in files.items():
        site.put(path, body)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    doc = next(a for a in result.model["artifacts"] if a["id"] == "DOC-001")
    assert doc["scope"]["status"] == "exact"
    fragments = doc["scope"]["fragments"]
    assert [f["path"] for f in fragments] == [
        "index.md",
        "part.inc",
        "nested.inc",
        "part.inc",
        "index.md",
        "part.inc",
        "nested.inc",
        "part.inc",
        "index.md",
    ]
    for path, text in files.items():
        pieces = [f for f in fragments if f["path"] == path]
        if path == "index.md":
            expected = text.rstrip()
        else:
            expected = text * 2
        raw = text.encode()
        assert (
            b"".join(
                raw[
                    f["region"]["byteOffset"] : f["region"]["byteOffset"]
                    + f["region"]["byteLength"]
                ]
                for f in pieces
            )
            == expected.encode()
        )
    occurrences = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(occurrences) == 4
    for occurrence in occurrences:
        region = occurrence["sourceRange"]
        witness(files[region["path"]].encode(), region["region"], "REQ-001")
        chain = region["placements"]
        assert chain[0]["path"] == "index.md"
        assert len(chain) == (2 if region["path"] == "nested.inc" else 1)
    assert (
        len(
            {
                o["sourceRange"]["placements"][0]["region"]["startLine"]
                for o in occurrences
            }
        )
        == 2
    )
    site.equals_clean(result, builder="tracey", strict=True)


def test_include_slice_without_physical_line_witness(site):
    """TST-44: a mid-line cut cannot be upgraded to an exact source slice."""
    site.put("part.inc", "PREFIX Included text.\n")
    site.index("# Title ^DOC-001\n\n```{include} part.inc\n:start-after: PREFIX\n```\n")
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    doc = next(a for a in result.model["artifacts"] if a["id"] == "DOC-001")
    assert doc["scope"]["status"] == "partial"
    assert doc["scope"]["unavailableFragments"]


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        (
            "    protected code\n    second line\n\n^SC-001",
            "    protected code\n    second line",
        ),
        (
            "Footnote [^a].\n\n[^a]: ^SC-001 First.\n\n    Last.",
            "[^a]: ^SC-001 First.\n\n    Last.",
        ),
        (
            ":::{list-table}\n:header-rows: 1\n\n* - ID\n  - Description\n* - ^SC-001\n  - First.\n\n    Last.\n* - other\n  - Sibling.\n:::",
            "* - ^SC-001\n  - First.\n\n    Last.",
        ),
        (
            ":::{glossary}\n^SC-001 Term\nAlternative\n    First.\n\n    Last.\n\nOther\n    Sibling.\n:::",
            "^SC-001 Term\nAlternative\n    First.\n\n    Last.",
        ),
        (
            "::::{tab-set}\n:::{tab-item} ^SC-001 Tab\nFirst.\n:::\n:::{tab-item} Other\nSibling.\n:::\n::::",
            ":::{tab-item} ^SC-001 Tab\nFirst.\n:::",
        ),
        (
            ":::{eval-rst}\n* ^SC-001 First.\n\n  Last.\n* Other.\n:::",
            "* ^SC-001 First.\n\n  Last.",
        ),
        (
            ":::{eval-rst}\n+------------+-------+\n| ID         | Text  |\n+============+=======+\n| ^SC-001    | First |\n+------------+-------+\n| Other      | Next  |\n+------------+-------+\n:::",
            "| ^SC-001    | First |\n+------------+-------+",
        ),
    ],
)
def test_native_structural_byte_extent(site, body, expected):
    """TST-44: independent source extents for the native structural adapters."""
    site.conf('extensions += ["sphinx_design"]')
    raw = ("# Title\n\n" + body + "\n\nUnrelated.\n").encode()
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    a = next(a for a in result.model["artifacts"] if a["id"] == "SC-001")
    assert a["scope"]["status"] == "exact"
    (fragment,) = a["scope"]["fragments"]
    witness(raw, fragment["region"], expected)
    witness(raw, a["markerRange"]["region"], "^SC-001")


def test_native_rst_include_placements(site):
    """TST-43/44: embedded native rST includes retain separate occurrences."""
    site.put("part.inc", "Included REQ-001.\n")
    main = "# Title ^DOC-001\n\n^REQ-001 Requirement.\n\n```{eval-rst}\n.. include:: part.inc\n\nBetween.\n\n.. include:: part.inc\n```\n"
    site.index(main)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    doc = next(a for a in result.model["artifacts"] if a["id"] == "DOC-001")
    assert doc["scope"]["status"] == "exact"
    assert [f["path"] for f in doc["scope"]["fragments"]] == [
        "index.md",
        "part.inc",
        "index.md",
        "part.inc",
        "index.md",
    ]
    occurrences = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(occurrences) == 2
    for o in occurrences:
        witness(b"Included REQ-001.\n", o["sourceRange"]["region"], "REQ-001")
        assert o["sourceRange"]["placements"][0]["path"] == "index.md"
    assert (
        len(
            {
                o["sourceRange"]["placements"][0]["region"]["startLine"]
                for o in occurrences
            }
        )
        == 2
    )


def test_external_csv_table_and_row_placements(site):
    """TST-44: native CSV row and its table preserve the external byte source."""
    raw = b'ID,Description\r\n"^TC-001","first, quoted\r\nsecond"\r\n'
    site.put("table.csv", raw)
    site.index(
        "# Title ^DOC-001\n\n```{csv-table} ^TAB-001 Caption\n:file: table.csv\n:header-rows: 1\n```\n\nAfter.\n"
    )
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    items = {a["id"]: a for a in result.model["artifacts"]}
    for ident in ("TAB-001", "DOC-001"):
        scope = items[ident]["scope"]
        assert scope["status"] == "exact"
        f = next(f for f in scope["fragments"] if f["path"] == "table.csv")
        assert f["region"]["byteLength"] == len(raw)
        assert f["placements"][0]["path"] == "index.md"
    row = items["TC-001"]
    assert row["markerRange"]["placements"][0]["path"] == "index.md"
    assert row["scope"]["fragments"][0]["placements"][0]["path"] == "index.md"


@pytest.mark.parametrize("newline", ["\n", "\r\n", "\r"])
def test_wrapped_and_protected_occurrence_ranges(site, newline):
    """TST-43: protected code and escapes do not steal physical occurrences."""
    lines = [
        "# Title",
        "",
        "^REQ-001 Requirement.",
        "",
        r"^TC-001 Uses `REQ-001`, \REQ-001, **REQ-001**, and REQ-001.",
        "Then REQ-001.",
    ]  # intentionally no final newline
    raw = newline.join(lines).encode()
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    occurrences = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(occurrences) == 3
    expected = [
        raw.index(b"**REQ-001") + 2,
        raw.index(b"and REQ-001") + 4,
        raw.index(b"Then REQ-001") + 5,
    ]
    assert [o["sourceRange"]["region"]["byteOffset"] for o in occurrences] == expected
    for o in occurrences:
        witness(raw, o["sourceRange"]["region"], "REQ-001")


def test_ambiguous_native_rstranges_are_not_guessed(site):
    """TST-43: repeated cell text must not be assigned to the wrong cell."""
    raw = (
        b"# Title\n\n^REQ-001 Requirement.\n\n"
        b"```{eval-rst}\n+---------+---------+\n| Left    | Right   |\n"
        b"+=========+=========+\n| REQ-001 | REQ-001 |\n+---------+---------+\n```\n"
    )
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    occurrences = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(occurrences) == 2
    exact = [
        o["sourceRange"]["region"]["byteOffset"]
        for o in occurrences
        if o["sourceRange"]
    ]
    assert len(exact) == len(set(exact))


def test_generated_and_graphical_provenance(site):
    """TST-43: generated and native graphical evidence has no invented byte extent."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("data.json", '{"id":"TC-001","target":"REQ-001"}')
    site.put(
        "asset.svg",
        '<svg xmlns="http://www.w3.org/2000/svg"><text id="a">REQ-001</text></svg>',
    )
    site.index(
        "# Title ^DOC-001\n\n^REQ-001 Requirement.\n\n```{datatemplate:json} data.json\n\n^{{ data.id }} Verifies {{ data.target }}.\n```\n\n```{figure} asset.svg\n^FIG-001 Caption.\n```\n"
    )
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    items = {a["id"]: a for a in result.model["artifacts"]}
    generated = items["TC-001"]
    assert generated["markerRange"] is None
    assert generated["scope"]["status"] == "generated"
    assert generated["generated"]["data"] == "data.json"
    assert items["DOC-001"]["scope"]["status"] == "partial"
    assert any(
        g["kind"] == "generated"
        for g in items["DOC-001"]["scope"]["unavailableFragments"]
    )
    occurrences = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(occurrences) == 2
    assert all(o["sourceRange"] is None for o in occurrences)
    resource = next(o["resource"] for o in occurrences if "resource" in o)
    assert resource["path"] == "asset.svg"
    assert resource["locator"]


def test_stale_missing_unsafe_source_observations(tmp_path):
    """TST-43: missing/changed/symlink inputs cannot claim immutable or local bytes."""
    from sphinx_tracey.provenance import source_versions

    root = tmp_path / "source"
    root.mkdir()
    raw = b"original"
    digest = hashlib.sha256(raw).hexdigest()
    (root / "stable.md").write_bytes(raw)
    (root / "changed.md").write_bytes(b"changed")
    outside = tmp_path / "private.md"
    outside.write_bytes(raw)
    (root / "escape.md").symlink_to(outside)
    records = {
        r.get("path"): r
        for r in source_versions(
            root,
            [
                ("stable.md", digest),
                ("changed.md", digest),
                ("missing.md", digest),
                ("../private.md", digest),
                ("escape.md", digest),
                ("stable.md", digest),
            ],
        )
    }
    assert records["stable.md"]["state"] == "local"
    assert (
        records["changed.md"]["state"]
        == records["missing.md"]["state"]
        == "unavailable"
    )
    assert "../private.md" not in records
    assert records["escape.md"]["state"] == "unavailable"
    assert "sha256" not in records["escape.md"]
    assert any(
        r["state"] == "unavailable" and r.get("reason") == "unsafe-path"
        for r in records.values()
    )


@pytest.mark.parametrize("directive", ["include", "literalinclude"])
def test_external_literal_listing_scope(site, directive):
    """TST-44: a listing preserves both its native invocation and literal bytes."""
    site.put("code.txt", "first\nsecond\n")
    option = ":literal:\n" if directive == "include" else ""
    text = "# Title\n\n```{" + directive + "} code.txt\n" + option + "```\n\n^SC-001\n"
    site.index(text)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    item = next(a for a in result.model["artifacts"] if a["id"] == "SC-001")
    assert item["scope"]["status"] == "exact"
    assert [f["path"] for f in item["scope"]["fragments"]] == ["index.md", "code.txt"]
    witness(
        b"first\nsecond\n", item["scope"]["fragments"][1]["region"], "first\nsecond"
    )


def test_parallel_provenance_with_includes(site):
    """TST-43/44: independent source ranges are invariant under parallel reads."""
    site.put("part.inc", "Included REQ-001.\n")
    site.put("other.md", "# Other ^DOC-002\n\n```{include} part.inc\n```\n")
    site.index(
        "# Title ^DOC-001\n\n```{toctree}\nother\n```\n\n^REQ-001 Requirement.\n\n```{include} part.inc\n```\n"
    )
    serial = site.build("tracey", strict=True, name="serial", jobs=1)
    parallel = site.build("tracey", strict=True, name="parallel", jobs=2)
    assert serial.statuscode == parallel.statuscode == 0
    assert serial.model == parallel.model


def test_scope_follows_include_introduced_sibling_heading(site):
    """TST-44 (REQ-056): RF-001 section closes in include and resumes in parent file."""
    site.index(
        "# Document ^DOC-001\n\n## First section ^SEC-001\n\nFirst paragraph.\n\n```{include} part.inc\n```\n\n^REQ-002 Following requirement.\n"
    )
    site.put("part.inc", "## Second section ^SEC-002\n\n^REQ-001 Second paragraph.\n")
    site.put("other.md", "---\norphan: true\n---\n# Independent ^DOC-002\n")

    def checked(result):
        assert result.statuscode == 0, result.warnings
        artifacts = {a["id"]: a for a in result.model["artifacts"]}

        def fragments(id_):
            scope = artifacts[id_]["scope"]
            assert scope["status"] == "exact", scope
            return [
                (
                    f["path"],
                    site.read(f["path"])[
                        f["region"]["byteOffset"] : f["region"]["byteOffset"]
                        + f["region"]["byteLength"]
                    ],
                )
                for f in scope["fragments"]
            ]

        assert fragments("SEC-001") == [
            (
                "index.md",
                b"## First section ^SEC-001\n\nFirst paragraph.\n\n```{include} part.inc\n```",
            )
        ]
        assert fragments("SEC-002") == [
            ("part.inc", b"## Second section ^SEC-002\n\n^REQ-001 Second paragraph."),
            ("index.md", b"\n\n^REQ-002 Following requirement."),
        ]
        assert artifacts["REQ-002"]["parent"] == "SEC-002"
        return result.model

    first = checked(site.build("tracey", name="stable", strict=True))
    assert checked(site.build("tracey", name="stable", strict=True)) == first
    assert (
        checked(site.build("tracey", name="parallel", strict=True, fresh=True, jobs=2))
        == first
    )


@pytest.mark.parametrize(
    "body",
    [
        "    {{ data.x }}",
        "{{ data.x }}",
        "{% if false %}{{ data.x }}{% endif %}",
        "{{ data.x }}\n\n    code",
    ],
)
def test_template_dependency_without_inline_nodes(site, body):
    """TST-43, TST-44 (REQ-055, REQ-056): RF-002 native template invocation independent of inline output."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("data.json", '{"x":"hello"}')
    site.index(
        "# Document ^DOC-001\n\n```{datatemplate:json} data.json\n\n" + body + "\n```\n"
    )
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    artifact = next(a for a in result.model["artifacts"] if a["id"] == "DOC-001")
    assert artifact["scope"]["status"] == "partial"
    generated = artifact["scope"]["unavailableFragments"]
    assert len(generated) == 1 and generated[0]["data"] == "data.json"
    source = next(
        s for s in result.model["sourceProvenance"] if s["path"] == "data.json"
    )
    assert source["sha256"] == hashlib.sha256(site.read("data.json")).hexdigest()


@pytest.mark.parametrize(
    "protected",
    [
        "[REQ-001](https://example.com/REQ-001)",
        '<span title="REQ-001">text</span>',
        "`REQ-001`",
        "\\REQ-001",
        "<https://example.com/REQ-001>",
    ],
)
def test_exact_occurrence_after_native_protected_inline(site, protected):
    """TST-43 (REQ-055): RF-003 native protected syntax does not hide a later witness."""
    site.index(
        "# Root\n\n^REQ-001 Requirement.\n\n^TC-001 Uses "
        + protected
        + " and REQ-001.\n"
    )
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    occurrences = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(occurrences) == 1
    region = occurrences[0]["sourceRange"]["region"]
    assert region["byteOffset"] == site.read().rindex(b"REQ-001")


@pytest.mark.parametrize(
    ("encoding", "codec", "prefix"),
    [
        ("utf-8-sig", "utf-8", b"\xef\xbb\xbf"),
        ("iso-8859-1", "iso8859-1", b""),
        ("utf-16", "utf-16-le", b"\xff\xfe"),
    ],
)
def test_csv_reversible_nondefault_encoding(site, encoding, codec, prefix):
    """TST-43, TST-44 (REQ-055): RF-004 BOM and declared reversible CSV encoding."""
    row = '"^TC-001","Café, first\r\nVerifies REQ-001."'
    raw = prefix + ("ID,Description\r\n" + row + "\r\n").encode(codec)
    site.put("table.csv", raw)
    site.index(
        "# Root\n\n^REQ-001 Requirement.\n\n```{csv-table}\n:file: table.csv\n:encoding: "
        + encoding
        + "\n:header-rows: 1\n```\n"
    )
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    artifact = next(a for a in result.model["artifacts"] if a["id"] == "TC-001")
    (fragment,) = artifact["scope"]["fragments"]
    for r, text in [
        (fragment, row),
        (artifact["markerRange"], "^TC-001"),
        (
            next(
                o["sourceRange"]
                for o in result.model["occurrences"]
                if o["target"] == "REQ-001"
            ),
            "REQ-001",
        ),
    ]:
        start, length = r["region"]["byteOffset"], r["region"]["byteLength"]
        assert r["encoding"] == codec
        assert raw[start : start + length] == text.encode(codec)

    from sphinx_tracey.tif import load, verify_source_bytes

    model = load(result.out / "project.tracey.json")
    assert set(verify_source_bytes(model, site.src).values()) == {"verified"}


def test_rst_generated_literal_dependency(site):
    """TST-44: native rST template with no inline observations retains dependency."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.put("data.json", '{"x":"hello"}')
    site.index(
        "# Document ^DOC-001\n\n```{eval-rst}\n.. datatemplate:json:: data.json\n\n   ::\n\n       {{ data.x }}\n```\n"
    )
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    doc = next(a for a in result.model["artifacts"] if a["id"] == "DOC-001")
    assert doc["scope"]["status"] == "partial"
    assert [f["data"] for f in doc["scope"]["unavailableFragments"]] == ["data.json"]


def test_repeated_native_cells_with_unique_context(site):
    """TST-43/44: separately witnessed repeated reference tokens in native table."""
    raw = (
        b"# Title ^DOC-001\n\n^REQ-001 Requirement.\n\n"
        b"```{eval-rst}\n+----------------------+----------------------+\n"
        b"| Left                 | Right                |\n"
        b"+======================+======================+\n"
        b"| ^TC-001 Uses REQ-001 | Also REQ-001 here.   |\n"
        b"+----------------------+----------------------+\n```\n"
    )
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    occurrences = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(occurrences) == 2
    assert [o["owner"] for o in occurrences] == ["TC-001", "TC-001"]
    assert [o["sourceRange"]["region"]["byteOffset"] for o in occurrences] == [
        raw.index(b"REQ-001", raw.index(b"^TC-001")),
        raw.rindex(b"REQ-001"),
    ]


def test_nested_template_dependency_refresh(site):
    """TST-44: generation within an include tracks actual changed dependency bytes."""
    site.conf('extensions += ["sphinxcontrib.datatemplates"]')
    site.index("# Document ^DOC-001\n\n```{include} part.inc\n```\n")
    site.put("part.inc", "```{datatemplate:json} data.json\n\n    {{ data.x }}\n```\n")
    site.put("other.md", "---\norphan: true\n---\n# Independent ^DOC-002\n")
    site.put("data.json", '{"x":"hello"}')

    def check(result):
        assert result.statuscode == 0, result.warnings
        doc = next(a for a in result.model["artifacts"] if a["id"] == "DOC-001")
        assert doc["scope"]["status"] == "partial"
        assert [f["data"] for f in doc["scope"]["unavailableFragments"]] == [
            "data.json"
        ]
        source = next(
            s for s in result.model["sourceProvenance"] if s["path"] == "data.json"
        )
        assert source["sha256"] == hashlib.sha256(site.read("data.json")).hexdigest()
        return result.model

    check(site.build("tracey", name="stable", strict=True))
    site.put("data.json", '{"x":"changed"}')
    changed = check(site.build("tracey", name="stable", strict=True))
    assert (
        check(site.build("tracey", name="fresh", strict=True, fresh=True, jobs=2))
        == changed
    )


def test_repeated_exact_references_beside_protected_syntax(site):
    """TST-43: punctuation escapes and protected links do not shift witnesses."""
    raw = (
        b"# Root\n\n^REQ-001 Requirement.\n\n"
        b"^TC-001 Uses [REQ-001](https://example.com/REQ-001) "
        b"and \\(REQ-001\\) and REQ-001.\n"
    )
    site.put("index.md", raw)
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    occurrences = [o for o in result.model["occurrences"] if o["target"] == "REQ-001"]
    assert len(occurrences) == 2
    assert [o["sourceRange"]["region"]["byteOffset"] for o in occurrences] == [
        raw.index(b"REQ-001", raw.index(b"and ")),
        raw.rindex(b"REQ-001"),
    ]


def test_nested_include_heading_returns_to_outer_document(site):
    """TST-44: native nested include closes a section and retains placement order."""
    site.index(
        "# Root ^DOC-001\n\n## One ^SEC-001\n\n```{include} outer.inc\n```\n\n^REQ-003 Outer document.\n\n## Three ^SEC-003\n\n^REQ-004 Last.\n"
    )
    site.put(
        "outer.inc",
        "^REQ-001 First.\n\n```{include} inner.inc\n```\n\n^REQ-002 Outer include.\n",
    )
    site.put("inner.inc", "## Two ^SEC-002\n\nInside second.\n")
    result = site.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    artifacts = {a["id"]: a for a in result.model["artifacts"]}
    for id_, expected in [
        ("REQ-001", "SEC-001"),
        ("REQ-002", "SEC-002"),
        ("REQ-003", "SEC-002"),
        ("REQ-004", "SEC-003"),
    ]:
        assert artifacts[id_]["parent"] == expected
    for id_, expected in [
        ("SEC-001", ["index.md", "outer.inc"]),
        ("SEC-002", ["inner.inc", "outer.inc", "index.md"]),
        ("SEC-003", ["index.md"]),
    ]:
        scope = artifacts[id_]["scope"]
        assert scope["status"] == "exact", scope
        assert [f["path"] for f in scope["fragments"]] == expected
    assert len(artifacts["SEC-002"]["scope"]["fragments"][0]["placements"]) == 2
