import json
import os
import shutil
import subprocess
from pathlib import Path

import pymupdf
from bs4 import BeautifulSoup

os.environ["PYTHONPATH"] = str(Path(__file__).parent.resolve())


def run(root):
    src = root / "src"
    shutil.copytree("fixture", src)

    def build(out, j=1, fail=False):
        result = subprocess.run(
            ["sphinx-build", "-W", "-q", "-j", str(j), src, out],
            check=False,
            capture_output=True,
            text=True,
        )
        if fail:
            assert result.returncode and "collision req-002" in result.stderr, (
                result.stderr
            )
            return
        assert not result.returncode, result.stderr
        pages = [
            BeautifulSoup((out / (name + ".html")).read_bytes(), "html.parser")
            for name in ["index", "target"]
        ]
        for a in pages[0].select('a[href^="target.html#"]'):
            assert pages[1].find(id=a["href"].split("#")[1]), a
        assert not any(page.select("a a") for page in pages)
        model = json.loads((out / "model.json").read_text())
        return model, [str(page.select_one("div.body")) for page in pages]

    serial = root / "serial"
    baseline = build(serial)
    assert baseline[0]["target"] == [f"req-{i:03d}" for i in range(1, 6)]
    assert 'class="external"' in (serial / "target.tree").read_text().replace(
        "classes=", "class="
    )
    inventory = subprocess.check_output(
        ["python", "-m", "sphinx.ext.intersphinx", serial / "objects.inv"], text=True
    )
    for key in baseline[0]["target"]:
        assert key in inventory
    assert baseline[1][0].count('href="target.html#req-') >= 4
    print("001/003 HTML, inventory, protected controls", baseline[0])
    with (root / "pdf.log").open("w") as log:
        subprocess.run(
            ["sphinx-build", "-M", "latexpdf", src, root / "pdf", "-W"],
            stdout=log,
            stderr=log,
            check=True,
        )
    pdf = pymupdf.open(root / "pdf/latex/probe.pdf")
    links = next(p for p in pdf if "Forward" in p.get_text()).get_links()
    dest = [(l["page"], tuple(l["to"])) for l in links]
    assert len(set(dest[:3])) == 3 and dest[0] == dest[3] and len(dest) >= 5
    assert all("REQ-001" in pdf[i].get_text() for i, _ in dest[:5])
    print("003 PDF", dest[:5], pdf.get_toc())
    parallel = root / "parallel"
    assert build(parallel, 2) == baseline
    for i, (name, old, new) in enumerate(
        [
            ("target.md", "Body", "Body\n\n#{REQ-006} Added"),
            ("target.md", "REQ-006", "REQ-007"),
            ("target.md", "#{REQ-007} Added", ""),
            ("part.inc", "REQ-005", "REQ-008"),
            ("conf.py", "project =", "vocabulary='Objects'\nproject ="),
            ("part.inc", "#{REQ-008}", "Moved"),
        ]
    ):
        p = src / name
        assert old in p.read_text()
        p.write_text(p.read_text().replace(old, new))
        if i == 5:
            with (src / "index.md").open("a") as f:
                f.write("\n#{REQ-008} Here\n")
        fresh = build(root / str(i))
        assert (
            fresh != baseline and build(serial) == fresh and build(parallel, 2) == fresh
        ), i
        baseline = fresh
        print("005", i, name, fresh[0])
    with (src / "target.md").open("a") as f:
        f.write("\n(req-002)=\n## Collision\n")
    build(root / "bad", fail=True)
    shutil.copy("fixture/target.md", src / "target.md")
    print("003 collision rejected")
    (src / "part.inc").write_bytes("é #REQ-001\r\n".encode())
    (src / "index.md").write_text(
        "# Root\n\n```{include} part.inc\n```\n\n```{include} part.inc\n```\n\n```{toctree}\ntarget\n```\n"
    )
    out = root / "includes"
    subprocess.run(["sphinx-build", "-W", "-q", src, out], check=True)
    for doc in ["index", "target"]:
        assert 'reftarget="req-001"' in (out / (doc + ".tree")).read_text()
        records = json.loads((out / (doc + ".includes.json")).read_text())
        assert records == [
            [doc, "part.inc", i, [[3, 11]]] for i in range(2 if doc == "index" else 1)
        ], records
        print("002 include instances", records)
