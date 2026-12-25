import os
import shutil
import signal
import socket
import subprocess
import time

from allocate import allocate
from playwright.sync_api import sync_playwright


def run(root):
    src = root / "watch"
    src.mkdir()
    p = src / "index.md"
    q = src / "second.md"
    for f in [p, q]:
        f.write_bytes(b"#{REQ} text\r\n")
    q.chmod(0o444)
    try:
        allocate(src)
    except PermissionError as e:
        print("004", e)
    else:
        raise AssertionError
    assert b"001" in p.read_bytes() and b"001" not in q.read_bytes()
    q.chmod(0o644)
    try:
        allocate(src, lambda f: f.write_text("editor"))
    except ValueError as e:
        print("004", e)
    else:
        raise AssertionError
    assert q.read_text() == "editor"
    q.write_text("#{REQ} another request")
    try:
        allocate(src, lambda f: (src / "new.md").write_text("#REQ-010"))
    except ValueError as e:
        assert "corpus changed" in str(e)
    else:
        raise AssertionError
    (src / "new.md").unlink()
    q.unlink()
    p.write_text("#{REQ} editor\n")
    subprocess.run(
        [
            "vi",
            "-Nu",
            "NONE",
            "-i",
            "NONE",
            "-es",
            "index.md",
            "-c",
            "set autoread",
            "-c",
            f"!python {os.path.abspath('allocate.py')} .",
            "-c",
            "checktime",
            "-c",
            "w! observed",
            "-c",
            "qa!",
        ],
        cwd=src,
        check=True,
    )
    assert (src / "observed").read_text() == "#{REQ-001} editor\n"
    print("004 Vim autoread after checktime")
    (src / "conf.py").write_text("extensions=['myst_parser']\nproject='Live'\n")
    p.write_text("# Live\n\n#REQ-008 reserved\n")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    log = root / "watch.log"
    with log.open("w") as stream:
        proc = subprocess.Popen(
            [
                "sphinx-autobuild",
                "--port",
                str(port),
                "--pre-build",
                f'python allocate.py "{src}"',
                src,
                root / "html",
            ],
            stdout=stream,
            stderr=stream,
            start_new_session=True,
        )
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page()
            for _ in range(60):
                with socket.socket() as s:
                    if not s.connect_ex(("127.0.0.1", port)):
                        break
                time.sleep(0.2)
            page.goto(f"http://127.0.0.1:{port}/")
            page.wait_for_timeout(600)
            for request in ["#{REQ} one\n\n#{REQ-} two", "#{REQ} three"]:
                with p.open("a") as f:
                    f.write("\n" + request + "\n")
                n = 10 if "two" in request else 11
                page.get_by_text(f"REQ-{n:03}", exact=False).first.wait_for(
                    timeout=15000
                )
                assert f"REQ-{n:03}" in p.read_text()
            time.sleep(3)
            count = log.read_text().count("allocated ")
            stamp = p.stat().st_mtime_ns
            assert not allocate(src)
            time.sleep(2)
            assert (
                count >= 3
                and count == log.read_text().count("allocated ")
                and stamp == p.stat().st_mtime_ns
            )
            print("004 browser reloads through 011, stable, prebuilds", count)
            browser.close()
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
        proc.wait(timeout=10)
