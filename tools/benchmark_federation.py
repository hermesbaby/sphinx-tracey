"""Measure read-only federation over two disposable Git inventories (TST-31, TST-54)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from sphinx_tracey.tif import dumps, load, semantic_projection


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        [
            "git",
            "-C",
            str(root),
            "-c",
            "user.name=Benchmark",
            "-c",
            "user.email=benchmark@example.invalid",
            *args,
        ],
        text=True,
        stderr=subprocess.PIPE,
    ).strip()


def init(root: Path):
    origin = root.parent / "origin.git"
    git(root.parent, "init", "--quiet", "--bare", "-b", "main", str(origin))
    git(root, "init", "--quiet", "-b", "main")
    git(root, "remote", "add", "origin", str(origin))
    commit(root)
    git(root, "push", "--quiet", "origin", "main")
    git(root, "remote", "set-head", "origin", "main")
    # Portable metadata only; this deliberately non-resolving URI is never fetched.
    git(
        root,
        "remote",
        "set-url",
        "origin",
        f"https://example.invalid/{root.parent.name}.git",
    )


def commit(root: Path):
    git(root, "add", ".")
    git(root, "commit", "--quiet", "-m", "Benchmark input")


def generate(root: Path, name: str, prefix: str, count: int, config, suppliers=0):
    root.mkdir(parents=True)
    (root / "conf.py").write_text(
        'extensions = ["sphinx_tracey"]\nhtml_theme = "basic"\n'
        f"project = {name!r}\ntracey_inventory = {config!r}\n"
        f'html_baseurl = "https://example.invalid/{name}/"\n',
        encoding="utf-8",
    )
    pages = []
    for start in range(1, count + 1, 20):
        page = f"page{start:05d}"
        pages.append(page)
        lines = [f"# Page {start}", ""]
        for n in range(start, min(start + 20, count + 1)):
            text = f"^{prefix}-{n:05d} Engineering item."
            if suppliers:
                target = (n - 1) % suppliers + 1
                text += f" Verifies SYS-{target:05d} and COMP-{target:05d}."
            lines.extend([text, ""])
        (root / (page + ".md")).write_text("\n".join(lines), encoding="utf-8")
    (root / "index.md").write_text(
        "# Binder\n\n```{toctree}\n" + "\n".join(pages) + "\n```\n",
        encoding="utf-8",
    )


def build(source: Path, builder: str, fresh=False) -> tuple[float, dict, int]:
    base = source.parent
    out = base / ("fresh" if fresh else "out")
    cache = base / ("fresh-cache" if fresh else "doctrees")
    start = time.perf_counter()
    subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-q",
            "-W",
            "-b",
            builder,
            "-d",
            str(cache),
            str(source),
            str(out),
        ],
        check=True,
        cwd=base,
    )
    elapsed = time.perf_counter() - start
    path = out / "index.tracey.json"
    assert git(source, "status", "--porcelain") == ""
    return elapsed, load(path), path.stat().st_size


def digest(model):
    return hashlib.sha256(dumps(semantic_projection(model)).encode()).hexdigest()


def measure(base: Path, provider_count: int, consumer_count: int):
    os.environ["SPHINX_TRACEY_CACHE"] = str(base / "inventory-cache")
    hubs, pins, evidence = [], [], []
    for name, prefix in (("system", "SYS"), ("components", "COMP")):
        hub = base / f"{name}-inventory.git"
        git(base, "init", "--quiet", "--bare", "-b", "main", str(hub))
        source = base / name / "source"
        generate(source, name, prefix, provider_count, str(hub))
        init(source)
        duration, model, size = build(source, "html")
        assert model["purpose"] == "inventory"
        assert len(model["items"]) == provider_count and not model["diagnostics"]
        pin = git(hub, "rev-parse", "HEAD")
        hubs.append(hub)
        pins.append(pin)
        evidence.append(
            {
                "project": name,
                "items": provider_count,
                "seconds": duration,
                "index_bytes": size,
                "inventory_revision": pin,
            }
        )
    source = base / "consumer" / "source"
    inputs = [hub.as_uri() + "@" + pin for hub, pin in zip(hubs, pins, strict=True)]
    generate(source, "consumer", "TC", consumer_count, inputs, provider_count)
    init(source)
    clean_s, clean, size = build(source, "tracey")
    unchanged_s, unchanged, unchanged_size = build(source, "tracey")
    expected = 2 * provider_count + consumer_count
    assert len(clean["items"]) == expected
    assert len(clean["occurrences"]) == 2 * consumer_count
    assert len(clean["relationships"]) == 2 * consumer_count
    assert clean["validity"] == "valid" and not clean["diagnostics"]
    assert clean["selection"]["complete"]
    selected = clean["selection"]["inventoryInputs"]
    assert len(selected) == 2
    assert {r["revisionId"] for r in selected} == set(pins)
    assert all(r["status"] == "current" and not r["publish"] for r in selected)
    assert digest(clean) == digest(unchanged) and size == unchanged_size
    page = source / "page00001.md"
    page.write_text(
        page.read_text(encoding="utf-8").replace(
            "Engineering item. Verifies SYS-00001 and COMP-00001.",
            "Engineering item. Verifies SYS-00001 and COMP-00001. See SYS-00001.",
            1,
        ),
        encoding="utf-8",
    )
    commit(source)
    changed_s, changed, changed_size = build(source, "tracey")
    fresh_s, fresh, _ = build(source, "tracey", fresh=True)
    assert changed["selection"]["complete"] and not changed["diagnostics"]
    assert len(changed["occurrences"]) == 2 * consumer_count + 1
    assert digest(changed) == digest(fresh)
    assert [git(hub, "rev-parse", "HEAD") for hub in hubs] == pins
    return {
        "providers": evidence,
        "consumer_items": consumer_count,
        "total_items": expected,
        "cross_repository_occurrences": 2 * consumer_count,
        "clean_seconds": clean_s,
        "unchanged_seconds": unchanged_s,
        "changed_seconds": changed_s,
        "changed_fresh_seconds": fresh_s,
        "index_bytes": size,
        "changed_index_bytes": changed_size,
        "semantic_digest": digest(clean),
        "changed_digest": digest(changed),
        "changed_clean_digest": digest(fresh),
        "supplier_refs_unchanged": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider-items", type=int, default=3000)
    parser.add_argument("--consumer-items", type=int, default=4000)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    if min(args.provider_items, args.consumer_items) <= 0:
        parser.error("item counts must be positive")
    with tempfile.TemporaryDirectory(prefix="tracey-federation-") as temp:
        report = measure(Path(temp), args.provider_items, args.consumer_items)
    if platform.system() == "Linux":
        import resource

        report["largest_child_peak_rss_bytes"] = (
            resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * 1024
        )
    report.update(platform=platform.platform(), python=sys.version.split()[0])
    output = json.dumps(report, indent=2) + "\n"
    if args.json:
        args.json.write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
