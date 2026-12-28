"""Verify actual binder TIF and local/handbook byte witnesses (TST-45/46/48/54)."""

import argparse
import subprocess
import tempfile
from pathlib import Path

from sphinx_tracey.tif import load, verify_source_bytes

HANDBOOK = "engineering-handbook"
HANDBOOK_URL = "https://github.com/hermesbaby/engineering-handbook.git"
HANDBOOK_SNAPSHOT = ".tracey/snapshots/engineering-handbook/main/project.tracey.json"
APPROVED_SOURCE = "399319ca8138d0d37b02e48a7a08c656aa0a1064"
APPROVED_INVENTORY = "c59aba79f8048a3cab3337c16f45de44bed476de"
HANDBOOK_IDS = {"HB-001", "HB-002", "HB-003"}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def selection(model):
    (selected,) = model["selection"]["externalProjects"]
    (witness,) = model["selection"]["inventoryInputs"]
    assert selected["id"] == HANDBOOK and selected["status"] == "selected"
    assert selected["branch"] == "main" and selected["inventoryInputs"] == [
        witness["id"]
    ]
    assert witness["status"] == "current" and witness["publish"] is False
    assert witness["ref"] in ("refs/heads/inventory", APPROVED_INVENTORY)
    return selected, witness


def check_handbook(model, snapshot, checkout):
    selected, _ = selection(model)
    producer = load(snapshot)
    assert producer["purpose"] == "inventory"
    assert producer["validity"] == "valid" and producer["selection"]["complete"]
    assert producer["project"]["id"] == HANDBOOK
    assert not producer["selection"]["externalProjects"]
    (revision,) = producer["versionControlProvenance"]
    assert revision["repositoryUri"] in (
        HANDBOOK_URL,
        HANDBOOK_URL.removesuffix(".git"),
    )
    assert revision["revisionId"] == selected["revisionId"]
    assert git(checkout, "rev-parse", "HEAD").decode().strip() == revision["revisionId"]
    states = verify_source_bytes(producer, checkout)
    assert states and set(states.values()) == {"verified"}, states

    # Match the imported source records against independently verified source
    # witnesses, without relying on inventory-local alias spellings.
    def witness(source):
        return (
            source["uri"],
            source["sha256"],
            source["byteLength"],
            source.get("encoding"),
        )

    foreign = [s for s in model["sources"] if s["repository"] == selected["repository"]]
    assert foreign and {witness(s) for s in foreign} == {
        witness(s) for s in producer["sources"]
    }
    assert {a["identity"]["id"] for a in producer["artifacts"]} == HANDBOOK_IDS
    imported = [a for a in model["artifacts"] if a["identity"]["project"] == HANDBOOK]
    assert {a["identity"]["id"] for a in imported} == HANDBOOK_IDS
    expected = {d["artifact"]["id"]: d["uri"] for d in producer["destinations"]}
    observed = {
        d["artifact"]["id"]: d["uri"]
        for d in model["destinations"]
        if d["artifact"]["project"] == HANDBOOK
    }
    assert expected == observed and set(observed) == HANDBOOK_IDS
    links = {
        r["target"]["id"]
        for r in model["relationships"]
        if r["source"] == {"id": "TAIL-001", "project": "sphinx-tracey"}
        and r["target"]["project"] == HANDBOOK
        and r["type"] == "references"
    }
    assert links == HANDBOOK_IDS
    return len(states)


def fetch_and_check(model):
    selected, witness = selection(model)
    assert selected["revisionId"] == APPROVED_SOURCE, selected
    assert witness["ref"] == witness["revisionId"] == APPROVED_INVENTORY, witness
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        git(root, "init", "-q")
        git(root, "fetch", "--depth=1", HANDBOOK_URL, witness["revisionId"])
        assert (
            git(root, "rev-parse", "FETCH_HEAD").decode().strip()
            == witness["revisionId"]
        )
        snapshot = root / "publication.json"
        snapshot.write_bytes(git(root, "show", f"FETCH_HEAD:{HANDBOOK_SNAPSHOT}"))
        git(root, "fetch", "--depth=1", HANDBOOK_URL, selected["revisionId"])
        git(root, "checkout", "--detach", "FETCH_HEAD")
        return check_handbook(model, snapshot, root)


def check(root: Path, path: Path, snapshot=None, checkout=None):
    model = load(path)
    assert model["contentProfile"] == "reference-only"
    assert model["validity"] == "valid"
    assert model["selection"]["complete"]
    selected, _ = selection(model)
    states = verify_source_bytes(model, root)
    assert states
    for source in model["sources"]:
        # The local checkout cannot verify foreign bytes. The separately
        # checked producer snapshot must independently verify every such byte.
        expected = (
            "unavailable"
            if source["repository"] == selected["repository"]
            else "verified"
        )
        assert states[source["id"]] == expected, source
    count = (
        check_handbook(model, snapshot, checkout)
        if snapshot
        else fetch_and_check(model)
    )
    guide = next(a for a in model["artifacts"] if a["identity"]["id"] == "GUIDE-001")
    fragments = guide["scope"]["fragments"]
    assert guide["scope"]["status"] == "exact"
    assert len(fragments) == 3
    assert fragments[1]["location"]["placements"]
    assert all(
        "text" not in f for a in model["artifacts"] for f in a["scope"]["fragments"]
    )
    print(
        f"Validated TIF: {len(model['artifacts'])} artifacts, "
        f"{sum(x == 'verified' for x in states.values())} verified local and "
        f"{count} independently verified handbook sources."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("--handbook-snapshot", type=Path)
    parser.add_argument("--handbook-checkout", type=Path)
    args = parser.parse_args()
    if bool(args.handbook_snapshot) != bool(args.handbook_checkout):
        parser.error("supply both handbook snapshot and checkout, or neither")
    check(args.root, args.model, args.handbook_snapshot, args.handbook_checkout)
