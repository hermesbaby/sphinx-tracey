"""Measure Tracey with a synthetic project (REQ-042, EXP-07).

::

    uv run python tools/benchmark.py --documents 1000 --items 10

The same documents are built with and without the extension. The report also
shows the time to derive the model and the number of similarity findings.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import pickle
import platform
import random
import shutil
import statistics
import tempfile
import time
import tracemalloc
from pathlib import Path

import myst_parser
import sphinx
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


# Fixed semantic witnesses from the frozen serial and parallel optimized
# reference runs. Update only for an authorized, independently verified semantic
# change, never to hide an unexpected difference.
REFERENCE_DIGESTS = {
    "semantic_sha256": "d7e02c209b401eef5168b518af6972432050da4dece32b38bde9492bb8d88160",
    "changed_semantic_sha256": "600c7c1f0ed26b4db49e5a34e3414467e66d0117fccc56ba9c4c3239b6fab95d",
    "changed_clean_semantic_sha256": "600c7c1f0ed26b4db49e5a34e3414467e66d0117fccc56ba9c4c3239b6fab95d",
}
RATIO_LIMITS = {
    "tracey_clean_seconds": 3.0,
    "unchanged_seconds": 0.5,
    "one_document_changed_seconds": 1.5,
}
SIZE_LIMITS = {"stored_facts_bytes": 30 * 1024**2, "index_bytes": 32 * 1024**2}


def positive(value: object) -> bool:
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def paired_ratios(samples: list[dict]) -> dict[str, list[float]]:
    return {
        key: [sample[key] / sample["native_clean_seconds"] for sample in samples]
        for key in RATIO_LIMITS
    }


def acceptance_failures(report: dict) -> list[str]:
    """Evaluate every mandatory observation of the fixed reference protocol."""
    failures = []
    if not str(report.get("platform", "")).startswith("Linux-"):
        failures.append("Linux reference runner required")
    if report.get("parallel") != 1:
        failures.append("one worker required")
    rss = report.get("process_peak_rss_bytes")
    if type(rss) is not int or not 0 < rss <= 2 * 1024**3:
        failures.append("invalid or excessive process peak RSS")
    samples = report.get("samples")
    if not isinstance(samples, list) or len(samples) != 3:
        return [*failures, "exactly three fresh trials required"]
    times_valid = True
    for number, sample in enumerate(samples, 1):
        if not isinstance(sample, dict):
            return [*failures, f"trial {number}: missing observation"]
        expected = {
            "documents": 1000,
            "items": 10000,
            "references": 30000,
            "diagnostics": {},
            **REFERENCE_DIGESTS,
        }
        for key, value in expected.items():
            if sample.get(key) != value:
                failures.append(f"trial {number}: unexpected {key}")
        for key, limit in SIZE_LIMITS.items():
            size = sample.get(key)
            if type(size) is not int or not 0 < size <= limit:
                failures.append(f"trial {number}: invalid or excessive {key}")
        for key in ("native_clean_seconds", *RATIO_LIMITS):
            if not positive(sample.get(key)):
                times_valid = False
                failures.append(f"trial {number}: invalid {key}")
    if times_valid:
        for key, ratios in paired_ratios(samples).items():
            median = statistics.median(ratios)
            if median > RATIO_LIMITS[key]:
                failures.append(
                    f"{key}: median paired ratio {median:.3f} exceeds {RATIO_LIMITS[key]}"
                )
    return failures


def generate(root: Path, documents: int, items: int) -> None:
    source = random.Random(42)
    names = [
        f"{FAMILIES[n % len(FAMILIES)]}-{n // len(FAMILIES) + 1:04d}"
        for n in range(documents * items)
    ]
    pages = [f"page{n:05d}" for n in range(documents)]
    toc = "\n".join(pages)
    (root / "index.md").write_text(
        f"# Index\n\n```{{toctree}}\n{toc}\n```\n", encoding="utf-8"
    )
    for number, page in enumerate(pages):
        lines = [f"# Page {number}", ""]
        for name in names[number * items : (number + 1) * items]:
            text = " ".join(source.choices(TEXT.split(), k=40))
            lines += [
                f"## Item ^{name}",
                "",
                f"{text}, see {source.choice(names)}.",
                "",
                f"Verifies {source.choice(names)} and {source.choice(names)}",
                "",
            ]
        (root / f"{page}.md").write_text("\n".join(lines), encoding="utf-8")


def build(root: Path, extension: str, parallel: int = 1) -> tuple[float, Sphinx]:
    (root / "conf.py").write_text(
        f'extensions = ["{extension}"]\nproject = "Benchmark"\nhtml_theme = "basic"\n'
        "myst_heading_anchors = 2\n",
        encoding="utf-8",
    )
    with patch_docutils(root), docutils_namespace():
        start = time.perf_counter()
        warnings = io.StringIO()
        app = Sphinx(
            root,
            root,
            root / "_out" / extension,
            root / "_cache" / extension,
            "html",
            status=None,
            warning=warnings,
            warningiserror=True,
            parallel=parallel,
        )
        app.build()
        if app.statuscode:
            raise RuntimeError(
                f"strict {extension} build failed: {warnings.getvalue()}"
            )
        return time.perf_counter() - start, app


def measure(
    documents: int, items: int, parallel: int, memory: bool, verify_changed: bool
) -> dict:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        generate(root, documents, items)
        native, _ = build(root, "myst_parser", parallel)
        clean, app = build(root, "sphinx_tracey", parallel)
        domain = app.env.get_domain("tracey")
        index = root / "_out" / "sphinx_tracey" / "index.tracey.json"

        def digest():
            value = json.loads(index.read_text(encoding="utf-8"))
            value.pop("build", None)
            return hashlib.sha256(
                json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")
            ).hexdigest()

        clean_digest = digest()
        start = time.perf_counter()
        domain.update()
        derive = time.perf_counter() - start
        unchanged, _ = build(root, "sphinx_tracey", parallel)
        if digest() != clean_digest:
            raise RuntimeError("unchanged build changed semantic index")
        codes: dict[str, int] = {}
        for item in domain.model.diagnostics:
            codes[item.code] = codes.get(item.code, 0) + 1
        result = {
            "documents": documents,
            "items": len(domain.model.items),
            "references": len(domain.model.occurrences),
            "native_clean_seconds": native,
            "tracey_clean_seconds": clean,
            "unchanged_seconds": unchanged,
            "derive_seconds": derive,
            "stored_facts_bytes": len(pickle.dumps(domain.data)),
            "index_bytes": index.stat().st_size,
            "semantic_sha256": clean_digest,
            "diagnostics": codes,
        }
        if memory:
            tracemalloc.start()
            domain.update()
            result["model_peak_bytes"] = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
        # The incremental edit changes authored relationships, not just mtimes.
        page = root / "page00000.md"
        with page.open("a", encoding="utf-8") as handle:
            handle.write(f"\n\nSee {FAMILIES[0]}-{1:04d}.\n")
        changed, _ = build(root, "sphinx_tracey", parallel)
        result["one_document_changed_seconds"] = changed
        result["changed_semantic_sha256"] = digest()
        if verify_changed:
            shutil.rmtree(root / "_cache" / "sphinx_tracey")
            shutil.rmtree(root / "_out" / "sphinx_tracey")
            build(root, "sphinx_tracey", parallel)
            result["changed_clean_semantic_sha256"] = digest()
            if (
                result["changed_semantic_sha256"]
                != result["changed_clean_semantic_sha256"]
            ):
                raise RuntimeError("changed incremental build differs from clean build")
        return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    parser.add_argument("--documents", type=int, default=1000)
    parser.add_argument("--items", type=int, default=10, help="per document")
    parser.add_argument("--parallel", type=int, default=1)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument(
        "--acceptance",
        action="store_true",
        help="enforce the reference acceptance criteria",
    )
    parser.add_argument("--skip-memory", action="store_true")
    parser.add_argument(
        "--verify-changed",
        action="store_true",
        help="compare changed incremental and fresh clean indexes",
    )
    parser.add_argument("--json", type=Path, help="write raw and median results")
    args = parser.parse_args()
    if min(args.documents, args.items, args.parallel, args.repeats) < 1:
        parser.error("document, item, worker and repeat counts must be positive")
    if args.acceptance and (
        (args.documents, args.items, args.parallel, args.repeats) != (1000, 10, 1, 3)
        or not args.verify_changed
        or not args.skip_memory
        or platform.system() != "Linux"
    ):
        parser.error(
            "acceptance requires the serial Linux reference, three trials, --verify-changed and --skip-memory"
        )
    samples = []
    for repeat in range(args.repeats):
        sample = measure(
            args.documents,
            args.items,
            args.parallel,
            not args.skip_memory,
            args.verify_changed,
        )
        samples.append(sample)
        print(f"run {repeat + 1}: {json.dumps(sample, sort_keys=True)}", flush=True)
    medians = {
        key: statistics.median(sample[key] for sample in samples)
        for key in samples[0]
        if key.endswith("_seconds")
    }
    result = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "sphinx": sphinx.__version__,
        "myst": myst_parser.__version__,
        "parallel": args.parallel,
        "samples": samples,
        "median_seconds": medians,
    }
    # On Linux this is the peak RSS for the entire benchmark process, not a
    # per-stage measure and not the sum of parallel child process memory.
    if platform.system() == "Linux":
        import resource

        result["process_peak_rss_bytes"] = (
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
        )
    ratios = paired_ratios(samples)
    result["paired_ratios"] = ratios
    result["median_paired_ratios"] = {
        key: statistics.median(values) for key, values in ratios.items()
    }
    result["elapsed_ranges_seconds"] = {
        key: [
            min(sample[key] for sample in samples),
            max(sample[key] for sample in samples),
        ]
        for key in medians
    }
    if args.acceptance:
        result["acceptance_failures"] = acceptance_failures(result)
    print(json.dumps(result, indent=2))
    if args.json:
        args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if args.acceptance and result["acceptance_failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
