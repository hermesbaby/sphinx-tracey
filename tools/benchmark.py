"""Measure Tracey with a synthetic project (REQ-042, EXP-07).

::

    uv run python tools/benchmark.py --documents 1000 --artifacts 10

The same documents are built with and without the extension. The report also
shows the time to derive the model and the number of similarity findings.
"""

from __future__ import annotations

import argparse
import io
import pickle
import random
import tempfile
import time
import tracemalloc
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.util.docutils import docutils_namespace, patch_docutils

TEXT = """\
The system shall authenticate operator before measurement and report result according to
ISO-13485 or IEC-62304 using UTF-8 via https://example.org/x with SHA-256 on COM-3 at 3.3V
within 10ms for well-known state-of-the-art cameras
"""
FAMILIES = (
    "REQ",
    "SYS",
    "SW-REQ",
    "HW-REQ",
    "RSK",
    "TC",
    "ADR",
    "DD",
    "UC",
    "SRS-CAMERA",
)


def generate(root: Path, documents: int, artifacts: int) -> None:
    source = random.Random(42)
    names = [
        f"{FAMILIES[n % len(FAMILIES)]}-{n // len(FAMILIES) + 1:04d}"
        for n in range(documents * artifacts)
    ]
    pages = [f"page{n:05d}" for n in range(documents)]
    toc = "\n".join(pages)
    (root / "index.md").write_text(
        f"# Index\n\n```{{toctree}}\n{toc}\n```\n", encoding="utf-8"
    )
    for number, page in enumerate(pages):
        lines = [f"# Page {number}", ""]
        for name in names[number * artifacts : (number + 1) * artifacts]:
            text = " ".join(source.choices(TEXT.split(), k=40))
            lines += [
                f"## Artifact ^{name}",
                "",
                f"{text}, see {source.choice(names)}.",
                "",
                f"Verifies {source.choice(names)} and {source.choice(names)}",
                "",
            ]
        (root / f"{page}.md").write_text("\n".join(lines), encoding="utf-8")


def build(root: Path, extension: str) -> tuple[float, Sphinx]:
    (root / "conf.py").write_text(
        f'extensions = ["{extension}"]\nproject = "Benchmark"\nhtml_theme = "basic"\n'
        "myst_heading_anchors = 2\n",
        encoding="utf-8",
    )
    with patch_docutils(root), docutils_namespace():
        start = time.perf_counter()
        app = Sphinx(
            root,
            root,
            root / "_out" / extension,
            root / "_cache" / extension,
            "html",
            status=None,
            warning=io.StringIO(),
        )
        app.build()
        return time.perf_counter() - start, app


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    parser.add_argument("--documents", type=int, default=1000)
    parser.add_argument("--artifacts", type=int, default=10, help="per document")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        generate(root, args.documents, args.artifacts)
        native, _ = build(root, "myst_parser")
        clean, app = build(root, "sphinx_tracey")
        domain = app.env.get_domain("tracey")
        start = time.perf_counter()
        domain.update()
        derive = time.perf_counter() - start
        unchanged, _ = build(root, "sphinx_tracey")
        codes: dict[str, int] = {}
        for item in domain.model.diagnostics:
            codes[item.code] = codes.get(item.code, 0) + 1
        print(f"documents               {args.documents}")
        print(f"artifacts               {len(domain.model.artifacts)}")
        print(f"references              {len(domain.model.occurrences)}")
        print(f"native clean build      {native:.1f} s")
        print(f"Tracey clean build      {clean:.1f} s")
        print(f"unchanged rebuild       {unchanged:.1f} s")
        print(f"derivation of the model {derive:.2f} s")
        print(f"stored facts            {len(pickle.dumps(domain.data)) / 1e6:.1f} MB")
        tracemalloc.start()
        domain.update()
        print(
            f"model, peak memory      {tracemalloc.get_traced_memory()[1] / 1e6:.0f} MB"
        )
        print(f"diagnostics             {codes or 'none'}")


if __name__ == "__main__":
    main()
