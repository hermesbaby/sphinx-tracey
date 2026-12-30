import os
import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    str(
        Path(__file__).parents[1]
        / "docs/04-verification-and-assurance/03-technical-feasibility"
        / "_listings/wp2"
    ),
)
from allocation_probe import PartialWriteError, Request, apply


def fixture(root):
    sources = {
        "a.md": "é ^REQ-000\r\n^REQ:0\r\n".encode(),
        "b.csv": b'"^REQ_00","hello, world"\r\n',
        "c.svg": b"<text>REQ-008 ^REQ-000</text>",
    }
    requests = []
    for name, tokens in [("a.md", [b"REQ-000", b"REQ:0"]), ("b.csv", [b"REQ_00"])]:
        for token in tokens:
            begin = sources[name].index(token)
            requests.append(Request(name, begin, begin + len(token), token))
    for name, contents in sources.items():
        (root / name).write_bytes(contents)
    return sources, requests


def test_batch_and_noop(tmp_path):
    sources, requests = fixture(tmp_path)
    occupied = [b"REQ-001", b"REQ-008"]
    expected = {
        "a.md": "é ^REQ-009\r\n^REQ:010\r\n".encode(),
        "b.csv": b'"^REQ_011","hello, world"\r\n',
    }
    before = {name: (tmp_path / name).stat().st_mtime_ns for name in sources}
    assert apply(tmp_path, sources, requests[::-1], occupied, dry_run=True) == expected
    assert {name: (tmp_path / name).stat().st_mtime_ns for name in sources} == before
    assert apply(tmp_path, sources, requests[::-1], occupied) == expected
    after = {name: (tmp_path / name).read_bytes() for name in sources}
    assert after == sources | expected
    assert (tmp_path / "c.svg").stat().st_mtime_ns == before["c.svg"]
    times = {name: (tmp_path / name).stat().st_mtime_ns for name in sources}
    assert apply(tmp_path, after, [], occupied) == {}
    assert {name: (tmp_path / name).stat().st_mtime_ns for name in sources} == times


def test_stale_unedited_resource(tmp_path):
    sources, requests = fixture(tmp_path)
    (tmp_path / "c.svg").write_bytes(b"changed")
    with pytest.raises(ValueError, match="stale corpus"):
        apply(tmp_path, sources, requests, [])
    assert (tmp_path / "a.md").read_bytes() == sources["a.md"]


def test_partial_failure(tmp_path):
    sources, requests = fixture(tmp_path)

    def fail_second(src, dest):
        if dest.name == "b.csv":
            raise OSError("injected failure")
        os.replace(src, dest)

    with pytest.raises(PartialWriteError) as error:
        apply(tmp_path, sources, requests, [], replace=fail_second)
    assert error.value.completed == ("a.md",)
    assert (tmp_path / "b.csv").read_bytes() == sources["b.csv"]
    assert (tmp_path / "a.md").read_bytes() != sources["a.md"]
