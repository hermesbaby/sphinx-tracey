"""TST-31: source lookup work is bounded without weakening exact positions."""

from sphinx_tracey import syntax
from sphinx_tracey.sources import LineFinder


def test_line_finder_scans_once(monkeypatch):
    scan = syntax.scan_references
    calls = []

    def counted(text):
        calls.append(text)
        yield from scan(text)

    monkeypatch.setattr(syntax, "scan_references", counted)
    text = "REQ-1 and REQ-1 then REQ-3"
    finder = LineFinder(text)
    assert finder.find("REQ-1") == 0
    assert finder.find("and") == 6
    assert finder.find("REQ-1") == 10
    assert finder.find("then") == 16
    assert finder.find("REQ-3") == text.index("REQ-3")
    assert len(calls) == 1


def test_ascii_provenance_does_not_encode_whole_file(tmp_path):
    """TST-31: repeated ranges use a constant-time ASCII byte mapping."""
    from sphinx_tracey.model import Span
    from sphinx_tracey.sources import SourceFile

    class NoEncoding(str):
        def encode(self, *args, **kwargs):
            raise AssertionError("unnecessary whole-file encoding")

    path = tmp_path / "source.md"
    path.write_bytes(b"\xef\xbb\xbfREQ-1\r\nREQ-2")
    source = SourceFile(path)
    source.text = NoEncoding(source.text)
    span = source.span(2, 0, "REQ-2")
    assert span == Span(10, 15)
    region = source.physical_range("source.md", span)
    assert (region.start_line, region.start_column) == (2, 1)
    assert (region.end_line, region.end_column) == (2, 6)
    assert source.physical_range("source.md", Span(9, 10)) is None


def test_multibyte_provenance(tmp_path):
    """TST-31: UTF-8 sparse mapping preserves exact byte and character offsets."""
    from sphinx_tracey.model import Span
    from sphinx_tracey.sources import SourceFile

    path = tmp_path / "source.md"
    content = "é€😀 REQ-1\r\nα REQ-2"
    path.write_bytes(content.encode("utf-8-sig"))
    source = SourceFile(path)
    for position in range(len(content) + 1):
        offset = len(content[:position].encode("utf-8-sig"))
        assert source._byte_offset(position) == offset
        assert source._character_offset(offset) == position
    for offset in range(3, len(path.read_bytes())):
        try:
            expected = len(path.read_bytes()[3:offset].decode("utf-8"))
        except UnicodeDecodeError:
            expected = None
        assert source._character_offset(offset) == expected
    assert source.physical_range("source.md", Span(4, 5)) is None
    path.write_bytes(b"REQ-1\xff")
    source = SourceFile(path)
    assert source.physical_range("source.md", Span(0, 5)) is None


def test_protected_cursor_and_exact_positions():
    finder = LineFinder("REQ-1 `REQ-1` REQ-2")
    assert finder.exact_positions == {"REQ-1": [0], "REQ-2": [14]}
    assert finder.find("REQ-1") == 0
    assert finder.find("REQ-2") == 14


def test_compact_mention_ranges_roundtrip():
    """TST-31: cached lexical witnesses retain every exact field and placement."""
    import pickle

    from sphinx_tracey.model import Mention, MentionRanges, PhysicalRange, Span

    placement = PhysicalRange("include.md", "a" * 64, "utf-8", 1, 1, 2, 1, Span(0, 5))
    witness = PhysicalRange(
        "source.md", "b" * 64, "utf-8", 2, 3, 2, 8, Span(12, 17), (placement,)
    )
    ranges = MentionRanges()
    context = ranges.context(
        witness.path, witness.sha256, witness.encoding, witness.placements
    )
    assert (
        ranges.context(
            witness.path, witness.sha256, witness.encoding, witness.placements
        )
        == context
    )
    mention = Mention("REQ-1", 1, 2, 3)
    ranges.record(mention, context, (2, 3, 2, 8), witness.span)
    restored = pickle.loads(pickle.dumps(ranges))
    assert restored.get(mention) == witness
    assert restored.get(Mention("REQ-2", 1, 2, 3)) is None


def test_document_snapshot_path_check_is_reused(tmp_path, monkeypatch):
    """TST-31: repeated range extraction reuses the same observed source check."""
    from pathlib import Path
    from types import SimpleNamespace

    from sphinx_tracey.collector import Collector

    root = tmp_path / "source"
    root.mkdir()
    source = root / "doc.md"
    source.write_text("REQ-1", encoding="utf-8")
    state = SimpleNamespace(
        env=SimpleNamespace(srcdir=root), _safe_sources={}, _source_root=None
    )
    resolve = Path.resolve
    calls = []

    def counted(path, *args, **kwargs):
        calls.append(path)
        return resolve(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", counted)
    for _ in range(10):
        assert Collector.safe_source(state, str(source))
    assert len(calls) == 2  # root and observed file
    assert not Collector.safe_source(state, str(tmp_path / "outside.md"))


def test_views_fingerprint_not_materialized_for_plain_documents():
    """TST-28/TST-31: no global view fingerprint when no document renders one."""
    from types import SimpleNamespace

    from sphinx_tracey.domain import TraceyDomain
    from sphinx_tracey.model import DocumentData

    state = SimpleNamespace(
        model=SimpleNamespace(items={}, occurrences=[], edges=None),
        documents={"index": DocumentData()},
        data={"fingerprints": {}},
    )
    assert TraceyDomain.outdated(state) == ["index"]
    assert TraceyDomain.outdated(state) == []


def test_inline_witness_matches_independent_byte_mapping(tmp_path):
    """TST-31: direct coordinates agree with the general exact byte mapping."""
    from sphinx_tracey.sources import SourceFile

    path = tmp_path / "source.md"
    content = "é€😀\r\nα REQ-2"
    for codec in ("utf-8-sig", "utf-16"):
        path.write_bytes(content.encode(codec))
        source = SourceFile(path, codec)
        span, coordinates = source.inline_witness(2, 2, "REQ-2")
        assert span is not None
        assert coordinates == source.range_coordinates(span) == (2, 3, 2, 8)
        assert source.inline_witness(2, 1, "REQ-2") == (None, None)
    path.write_bytes(b"REQ-1\xff")
    source = SourceFile(path)
    assert source.inline_witness(1, 0, "REQ-1")[1] is None
