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
