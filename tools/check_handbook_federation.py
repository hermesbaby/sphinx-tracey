"""WP-22/TST-54: publish the actual consumer locally and analyze both inventories."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

from check_tif_runtime import APPROVED_INVENTORY, HANDBOOK_URL

from sphinx_tracey.tif import load


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def build(source, output, builder, env):
    subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            builder,
            "-W",
            "--keep-going",
            str(source),
            str(output),
        ],
        env=env,
        check=True,
    )


def main(root, model_path):
    model = load(model_path)
    branch = model["project"]["branch"]
    assert model["validity"] == "valid" and model["selection"]["complete"]
    assert branch and model["project"]["id"] == "sphinx-tracey"
    (own,) = [
        v
        for v in model["versionControlProvenance"]
        if v["id"] == model["project"]["sourceRepository"]
    ]
    assert own["revisionId"] == git(root, "rev-parse", "HEAD")
    expected_path = (
        ".tracey/snapshots/sphinx-tracey/"
        + quote(branch, safe="").replace(".", "%2E")
        + "/index.tracey.json"
    )
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        inventory = temp / "product.git"
        # Empty default-branch inventory: no network publication is configured.
        git(temp, "init", "--bare", "-b", "main", str(inventory))
        env = os.environ.copy()
        env["TRACEY_DOCS_VERIFICATION_INVENTORY"] = str(inventory)
        env.pop("TRACEY_HANDBOOK_INVENTORY", None)
        build(root / "docs", temp / "product-html", "html", env)
        head = git(inventory, "rev-parse", "refs/heads/main")
        listing = git(inventory, "ls-tree", "-r", "--name-only", head).splitlines()
        assert listing == [expected_path]
        publication = temp / "product.json"
        publication.write_text(
            git(inventory, "show", f"{head}:{listing[0]}"), encoding="utf-8"
        )
        producer = load(publication)
        assert producer["purpose"] == "inventory"
        assert producer["project"]["branch"] == branch
        (publication_source,) = [
            v
            for v in producer["versionControlProvenance"]
            if v["id"] == producer["project"]["sourceRepository"]
        ]
        assert publication_source["revisionId"] == own["revisionId"]
        assert producer["validity"] == "valid" and producer["selection"]["complete"]
        assert "inventoryInputs" not in producer["selection"]
        assert {p["id"] for p in producer["selection"]["externalProjects"]} == {
            "engineering-handbook"
        }
        assert all(
            a["identity"]["project"] == "sphinx-tracey" for a in producer["items"]
        )
        assert "TAIL-001" in {a["identity"]["id"] for a in producer["items"]}

        verify_analysis(temp, inventory, head, branch, env)
        print("Verified actual product publication.")


def verify_analysis(temp, inventory, head, branch, env):
    analysis = temp / "analysis"
    analysis.mkdir()
    git(analysis, "init", "-b", branch)
    git(analysis, "config", "user.name", "Tracey verification")
    git(analysis, "config", "user.email", "tracey@example.invalid")
    git(
        analysis,
        "remote",
        "add",
        "origin",
        "https://example.invalid/wp22-analysis.git",
    )
    git(
        analysis,
        "symbolic-ref",
        "refs/remotes/origin/HEAD",
        "refs/remotes/origin/main",
    )
    (analysis / "index.md").write_text(
        "# Separate inventory analysis\n", encoding="utf-8"
    )
    (analysis / "conf.py").write_text(
        'project = "wp22-analysis"\nextensions = ["myst_parser", "sphinx_tracey"]\n'
        f"tracey_inventory = {[f'{HANDBOOK_URL}@{APPROVED_INVENTORY}', str(inventory)]!r}\n",
        encoding="utf-8",
    )
    git(analysis, "add", ".")
    git(analysis, "commit", "-m", "Independent analysis context")
    env.pop("TRACEY_DOCS_VERIFICATION_INVENTORY", None)
    build(analysis, temp / "analysis-model", "tracey", env)
    combined_path = temp / "analysis-model" / "index.tracey.json"
    combined = load(combined_path)
    assert combined["validity"] == "valid" and combined["selection"]["complete"]
    assert {p["id"] for p in combined["selection"]["externalProjects"]} == {
        "engineering-handbook",
        "sphinx-tracey",
    }
    assert len(combined["selection"]["inventoryInputs"]) == 2
    assert all(
        not w["publish"] and w["status"] == "current"
        for w in combined["selection"]["inventoryInputs"]
    )
    result = subprocess.check_output(
        [
            sys.executable,
            "-m",
            "sphinx_tracey.cli",
            "query",
            str(combined_path),
            "--source-project",
            "engineering-handbook",
            "--source-id",
            "HB-001",
            "--target-project",
            "sphinx-tracey",
            "--target-id",
            "TAIL-001",
            "--relationship",
            "references",
            "--direction",
            "backward",
            "--format",
            "json",
        ],
        text=True,
    )
    # The independent CLI confirms the same backward relationship.
    data = json.loads(result)
    assert data["status"] == "complete" and data["coverage"] == 100.0
    assert len(data["paths"]) == 1 and len(data["paths"][0]["steps"]) == 1
    print(json.dumps(data, indent=2))
    assert git(inventory, "rev-parse", "refs/heads/main") == head
    assert {
        edge["target"]["id"]
        for edge in combined["relationships"]
        if edge["source"] == {"id": "TAIL-001", "project": "sphinx-tracey"}
        and edge["target"]["project"] == "engineering-handbook"
        and edge["type"] == "references"
    } == {"HB-001", "HB-002", "HB-003", "HB-004"}
    print("Verified two read-only inventories and independent backlink.")


if __name__ == "__main__":
    main(Path.cwd(), Path(sys.argv[1]))
