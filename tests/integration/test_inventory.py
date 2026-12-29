"""Distributed traceability with disposable Git repositories (EXP-06)."""

from __future__ import annotations

import json
import shutil
import threading

import pytest

from sphinx_tracey.git import git as raw_git
from sphinx_tracey.git import normalize_url, redact
from sphinx_tracey.inventory import (
    Repository,
    Snapshot,
    SnapshotError,
    Synchronizer,
    encode,
    snapshot_path,
    tif_path,
)


class Project:
    """A documentation project in its own Git repository."""

    def __init__(self, make_site, git, hub, name, text):
        self.git, self.hub, self.name = git, hub, name
        self.site = make_site(name)
        self.site.conf(
            f'project = "{name}"\ntracey_inventory = {str(hub.path)!r}\n'
            f'html_baseurl = "https://docs.example.org/{name}/"\n'
        )
        self.site.index(text)
        self.root = self.site.src
        origin = self.site.base / "origin.git"
        git(self.site.base, "init", "--quiet", "--bare", "-b", "main", str(origin))
        git(self.root, "init", "--quiet", "-b", "main")
        git(self.root, "remote", "add", "origin", str(origin))
        self.commit()
        git(self.root, "push", "--quiet", "origin", "main")
        git(self.root, "remote", "set-head", "origin", "main")
        git(
            self.root,
            "remote",
            "set-url",
            "origin",
            f"https://example.invalid/{name}.git",
        )

    def commit(self, text=None):
        if text is not None:
            self.site.index(text)
        self.git(self.root, "add", ".")
        self.git(self.root, "commit", "--quiet", "--allow-empty", "-m", "change")
        return self.git(self.root, "rev-parse", "HEAD")

    def branch(self, name):
        self.git(self.root, "checkout", "--quiet", "-b", name)

    def build(self, builder="html", **options):
        return self.site.build(builder, **options)


class Hub:
    """The inventory repository."""

    def __init__(self, path, git):
        self.path, self.git = path, git
        path.mkdir()
        git(path, "init", "--quiet", "--bare", "-b", "main")

    def files(self):
        try:
            return self.git(
                self.path, "ls-tree", "-r", "--name-only", "main"
            ).splitlines()
        except Exception:
            return []

    def snapshot(self, project, branch="main"):
        return json.loads(
            self.git(self.path, "show", f"main:{tif_path(project, branch)}")
        )

    def ids(self, project, branch="main"):
        return [a["identity"]["id"] for a in self.snapshot(project, branch)["items"]]

    def head(self):
        return self.git(self.path, "rev-parse", "main")


@pytest.fixture
def hub(tmp_path, git):
    return Hub(tmp_path / "hub.git", git)


@pytest.fixture
def project(make_site, git, hub):
    return lambda name, text: Project(make_site, git, hub, name, text)


def test_publication_and_external_links(project, hub):
    """TST-22, TST-23, TST-25 (REQ-029 to REQ-031, REQ-033, REQ-035)."""
    producer = project("sys.tem", "# T\n\n## Login ^SYS-001\n\n^SYS-002 secret text\n")
    result = producer.build(strict=True)
    assert result.warnings == "" and "published 2 items" in result.status
    assert hub.files() == [".tracey/snapshots/sys%2Etem/main/index.tracey.json"]
    snapshot = hub.snapshot("sys.tem")
    assert snapshot["versionControlProvenance"][0]["revisionId"] == producer.git(
        producer.root, "rev-parse", "HEAD"
    )
    assert (
        snapshot["project"]["defaultBranch"] == snapshot["project"]["branch"] == "main"
    )
    assert [(a["identity"]["id"], a["scope"]["kind"]) for a in snapshot["items"]] == [
        ("SYS-001", "section"),
        ("SYS-002", "paragraph"),
    ]
    assert [d["uri"] for d in snapshot["destinations"]] == [
        "https://docs.example.org/sys.tem/index.html#SYS-001",
        "https://docs.example.org/sys.tem/index.html#SYS-002",
    ]
    assert all("title" not in a for a in snapshot["items"])
    assert "secret text" not in json.dumps(snapshot)

    consumer = project(
        "Software",
        "# T\n\n^SW-001 satisfies SYS-001\n\nLater SYS-009\n"
        "\n```{tracey-list}\n:external:\n```\n",
    )
    result = consumer.build()
    assert result.codes == ["5:undefined_reference"]
    assert (
        'href="https://docs.example.org/sys.tem/index.html#SYS-001" title="sys.tem"'
        in result.body()
    )
    model = consumer.build("tracey")
    assert ("SW-001", "satisfies", "SYS-001") in model.edges
    # An unresolved reference to a third project must not block its publication.
    assert hub.ids("Software") == ["SW-001"]


def test_inventory_snapshot_namespace(make_site, git, hub, tmp_path):
    """TST-55 (REQ-030, ADR-025): fixed namespace and unrelated content."""
    other = Hub(tmp_path / "old.git", git)
    legacy = Project(make_site, git, other, "Old", "# T\n\n^OLD-1 x\n")
    legacy.build(strict=True)
    old_bytes = json.dumps(other.snapshot("Old")).encode()
    repo = Repository(str(hub.path), tmp_path / "namespace-seed")
    parent = repo.fetch()
    unrelated = {
        "README.md": b"Keep root\n",
        ".tracey/README.md": b"Keep sibling\n",
        "projects/Old/main/index.tracey.json": old_bytes,
    }
    for path, data in unrelated.items():
        parent = repo.commit(parent, path, data, "Seed unrelated content")
    repo.push(parent)
    reader = Project(make_site, git, hub, "Reader", "# T\n\n^OLD-2 OLD-1\n")
    result = reader.build()
    assert "OLD-1 is not defined" in result.warnings
    assert "https://docs.example.org/Old/" not in result.body()

    producer = Project(make_site, git, hub, "sys.tem", "# T\n\n^SYS-1 x\n")
    producer.branch("feature/a.b")
    assert producer.build(strict=True).warnings == ""
    expected = ".tracey/snapshots/sys%2Etem/feature%2Fa%2Eb/index.tracey.json"
    assert expected in hub.files()
    reader.branch("feature/a.b")
    reader.commit("# T\n\n^R-1 SYS-1\n")
    result = reader.build(strict=True)
    assert 'href="https://docs.example.org/sys.tem/index.html#SYS-1"' in result.body()
    for path, data in unrelated.items():
        assert raw_git("show", f"main:{path}", cwd=hub.path) == data
    assert set(hub.files()) == {
        *unrelated,
        expected,
        ".tracey/snapshots/Reader/main/index.tracey.json",
        ".tracey/snapshots/Reader/feature%2Fa%2Eb/index.tracey.json",
    }


def test_identical_snapshots_are_not_committed_again(project, hub):
    """TST-25 (REQ-033)."""
    producer = project("P", "# T\n\n^P-1 x\n")
    producer.build()
    head = hub.head()
    producer.build(fresh=True)
    assert hub.head() == head


def test_branches(project, hub):
    """TST-22 (REQ-030, REQ-031): matching branch, else default, no mixing."""
    producer = project("P", "# T\n\n^P-1 x\n\n^P-2 x\n")
    producer.build()
    producer.branch("feature/a.b")
    producer.commit("# T\n\n^P-1 x\n\n^P-3 x\n")
    producer.build()
    assert ".tracey/snapshots/P/feature%2Fa%2Eb/index.tracey.json" in hub.files()

    consumer = project("C", "# T\n\n^C-1 P-1 P-2 P-3\n")
    assert consumer.build().warnings.count("P-3 is not defined") == 1
    consumer.branch("feature/a.b")
    result = consumer.build()
    # P-2 exists on the default branch only and does not reappear.
    assert "P-2 is not defined" in result.warnings and "P-3 is" not in result.warnings
    consumer.branch("other")
    assert "P-3 is not defined" in consumer.build().warnings


def test_own_snapshot_does_not_compete(project, hub):
    """TST-23 (REQ-031)."""
    producer = project("P", "# T\n\n^P-1 x\n\n^P-2 x\n")
    producer.build()
    producer.site.index("# T\n\n^P-1 y P-2\n")
    assert producer.build().codes == ["3:undefined_reference"]


def test_global_ambiguity(project, hub):
    """TST-23 (REQ-005, REQ-009, REQ-031): no silent precedence."""
    project("P", "# T\n\n^P-1 x\n\n^X-1 x\n").build()
    consumer = project("C", "# T\n\n^P-1 y\n\n^X_1 y\n\n^C-1 P-1\n")
    result = consumer.build()
    assert result.codes == ["3:inventory_conflict", "5:duplicate_number"]
    assert 'href="#P-1"' not in result.body()
    assert hub.files() == [".tracey/snapshots/P/main/index.tracey.json"]


def test_missing_destination(project, hub):
    """TST-23 (REQ-035)."""
    producer = project("P", "# T\n\n^P-1 x\n")
    producer.site.conf(f'project = "P"\ntracey_inventory = {str(hub.path)!r}\n')
    producer.commit()
    producer.build()
    result = project("C", "# T\n\n^C-1 P-1\n").build()
    assert result.codes == ["3:missing_destination"]
    assert '<span class="tracey-ref">P-1</span>' in result.body()


def test_allocation_respects_external_numbers(project, hub, capsys):
    """TST-11, TST-23 (REQ-009, REQ-010, REQ-031)."""
    from sphinx_tracey import cli

    project("P", "# T\n\n^X-0041 x\n").build()
    consumer = project("C", "# T\n\n^X-000 y\n")
    head = hub.head()
    assert cli.main(["allocate", str(consumer.root)]) == 0
    assert b"^X-0042 y" in consumer.site.read()
    assert hub.head() == head


def test_offline(project, hub, tmp_path):
    """TST-24 (REQ-021, REQ-032, REQ-035): cache, then local data, never success."""
    project("P", "# T\n\n^P-1 x\n").build()
    consumer = project("C", "# T\n\n^C-1 P-1\n")
    assert consumer.build().warnings == ""
    hub.path.rename(tmp_path / "moved")
    result = consumer.build(strict=True)
    assert result.statuscode == 1 and "inventory_stale" in result.codes
    assert "https://docs.example.org/P/index.html#P-1" in result.body()
    (tmp_path / "cache").rename(tmp_path / "old cache")
    result = consumer.build()
    assert "inventory_unavailable" in result.codes
    assert ">[C-1]<" in result.body() and "example.org/P" not in result.body()


def test_authentication(project, hub, monkeypatch, tmp_path):
    """TST-24 (REQ-032): a refused login is reported without the credentials."""
    from sphinx_tracey import inventory
    from sphinx_tracey.git import GitError

    consumer = project("C", "# T\n\n^C-1 x\n")
    original = inventory.git

    def refuse(*args, **options):
        if args[0] == "ls-remote":
            raise GitError(
                "fatal: Authentication failed for 'https://user:secret@x.org/i.git'"
            )
        return original(*args, **options)

    monkeypatch.setattr(inventory, "git", refuse)
    result = consumer.build()
    assert {"inventory_authentication", "inventory_unavailable"} <= set(result.codes)
    assert "secret" not in result.warnings


@pytest.mark.parametrize("content", [b"no json", b"[]", b'{"schema_version": 2}', None])
def test_corrupt_snapshots(project, hub, content):
    """TST-24 (REQ-032): foreign data are validated and never fall back."""
    project("P", "# T\n\n^P-1 x\n").build()
    repository = Repository(str(hub.path))
    parent = repository.fetch()
    path = tif_path("P", "main")
    if content is None:
        content = repository.files(parent)[path].replace(b'"P-1"', b'"P-"')
    repository.push(repository.commit(parent, path, content, "corrupt"))
    result = project("C", "# T\n\n^C-1 x\n").build()
    assert "inventory_unavailable" in result.codes and "is invalid" in result.warnings


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        (lambda p: p.site.index("# T\n\n^P-1 x\n\n^P-2 dirty\n"), "is not committed"),
        (
            lambda p: p.site.put("new.md", "---\norphan: true\n---\n# N\n\n^P-3 x\n"),
            "is not committed",
        ),
        (lambda p: p.commit("# T\n\n^P-1 x\n\n^P- broken\n"), "has errors"),
        (lambda p: p.commit("# T\n\n^P-1 x\n\n^P-000 pending\n"), "has errors"),
        (lambda p: p.git(p.root, "remote", "remove", "origin"), "default branch"),
    ],
)
def test_ineligible_states(project, hub, change, reason):
    """TST-25 (REQ-033, REQ-041): only valid committed states are published."""
    producer = project("P", "# T\n\n^P-1 x\n")
    change(producer)
    result = producer.build()
    assert "not published" in result.status and reason in result.status
    assert hub.files() == []


def test_strict_builds_with_warnings_do_not_publish(project, hub):
    """TST-25 (REQ-033)."""
    producer = project("P", "# T\n\n^P-1 x [broken](missing.md)\n")
    assert producer.build(strict=True).statuscode == 1 and hub.files() == []
    assert producer.build(name="other").statuscode == 0 and hub.files() != []


@pytest.mark.parametrize(
    ("env", "branch", "publishes", "warns"),
    [
        ({}, None, False, True),
        (
            {
                "GITHUB_ACTIONS": "true",
                "GITHUB_REF_TYPE": "branch",
                "GITHUB_REF_NAME": "ci/x",
                "GITHUB_SHA": "HEAD",
            },
            "ci/x",
            True,
            False,
        ),
        (
            {
                "GITHUB_ACTIONS": "true",
                "GITHUB_REF_TYPE": "branch",
                "GITHUB_REF_NAME": "ci/x",
                "GITHUB_SHA": "0000",
            },
            None,
            False,
            True,
        ),
        (
            {
                "GITHUB_ACTIONS": "true",
                "GITHUB_REF_TYPE": "branch",
                "GITHUB_HEAD_REF": "pr",
            },
            "pr",
            False,
            False,
        ),
        (
            {
                "GITHUB_ACTIONS": "true",
                "GITHUB_REF_TYPE": "tag",
                "GITHUB_REF_NAME": "v1",
            },
            None,
            False,
            False,
        ),
        (
            {"GITLAB_CI": "true", "CI_COMMIT_BRANCH": "lab", "CI_COMMIT_SHA": "HEAD"},
            "lab",
            True,
            False,
        ),
        ({"GITLAB_CI": "true", "CI_COMMIT_TAG": "v1"}, None, False, False),
    ],
)
def test_detached_checkouts(project, hub, monkeypatch, env, branch, publishes, warns):
    """TST-25 (REQ-029, REQ-033): trust the CI context, but never guess a branch."""
    producer = project("P", "# T\n\n^P-1 x\n")
    head = producer.commit()
    producer.git(producer.root, "checkout", "--quiet", "--detach")
    for key, value in env.items():
        monkeypatch.setenv(key, head if value == "HEAD" else value)
    result = producer.build()
    assert ("inventory_unavailable" in result.codes) is warns
    assert hub.files() == ([tif_path("P", branch)] if publishes else [])


def test_unrelated_and_stale_updates(project, hub, git, tmp_path):
    """TST-26 (REQ-033, REQ-034): keep other snapshots, refuse older revisions."""
    first, second = project("A", "# T\n\n^A-1 x\n"), project("B", "# T\n\n^B-1 x\n")
    first.build()
    second.build()
    old = git(first.root, "rev-parse", "HEAD")
    first.commit("# T\n\n^A-1 x\n\n^A-2 x\n")
    first.build()
    assert hub.ids("A") == ["A-1", "A-2"] and hub.ids("B") == ["B-1"]
    git(first.root, "reset", "--quiet", "--hard", old)
    result = first.build(strict=True)
    assert (
        "inventory_conflict" in result.codes
        and "is newer than this build" in result.warnings
    )
    assert result.statuscode == 1
    # A rewritten branch has no known relation to the published revision.
    first.commit("# T\n\n^A-3 x\n")
    result = first.build()
    assert "no known ancestor" in result.warnings and hub.ids("A") == ["A-1", "A-2"]
    assert git(hub.path, "rev-list", "--count", "main") == "3"


def test_project_name_collision(project, hub):
    """TST-26 (REQ-034): another repository must not take over a project."""
    project("P", "# T\n\n^P-1 x\n").build()
    shutil.move(hub.path.parent / "P", hub.path.parent / "moved")
    other = project("P", "# T\n\n^P-9 x\n")
    other.git(
        other.root, "remote", "set-url", "origin", "https://example.org/other.git"
    )
    result = other.build()
    assert "inventory_conflict" in result.codes and "already used by" in result.warnings
    assert hub.ids("P") == ["P-1"]


def test_concurrent_publications(project, hub, monkeypatch, tmp_path):
    """TST-26 (REQ-034): racing projects retry and lose nothing."""
    from sphinx_tracey.git import SourceContext

    names = [f"P{number}" for number in range(4)]
    projects = [project(name, f"# T\n\n^{name}X-1 x\n") for name in names]
    errors = []

    def publish(index):
        item = projects[index]
        context = SourceContext.discover(item.root)
        # Separate caches simulate separate computers.
        repository = Repository(str(hub.path), tmp_path / f"cache{index}")
        synchronizer = Synchronizer(str(hub.path), item.name, context, repository)
        snapshot = Snapshot(
            item.name,
            "main",
            "main",
            context.commit,
            context.committed,
            context.repository,
            (),
        )
        try:
            assert synchronizer.upload(snapshot)
        except Exception as exc:
            errors.append(exc)

    threads = [
        threading.Thread(target=publish, args=(i,)) for i in range(len(projects))
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    assert hub.files() == [snapshot_path(name, "main") for name in names]


def test_refused_push_keeps_the_publication(project, hub):
    """TST-26 (REQ-032, REQ-034): no force, and the failure is visible."""
    producer = project("P", "# T\n\n^P-1 x\n")
    producer.build()
    hook = hub.path / "hooks" / "pre-receive"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    producer.commit("# T\n\n^P-2 x\n")
    result = producer.build(strict=True)
    assert result.statuscode == 1 and "inventory_unavailable" in result.codes
    assert hub.ids("P") == ["P-1"]


def test_incremental_consumer(project, hub):
    """TST-28 (REQ-037): a changed inventory updates the affected pages."""
    producer = project("P", "# T\n\n^P-1 x\n")
    producer.build()
    consumer = project("C", "# T\n\n^C-1 P-1 P-2\n")
    assert "P-2 is not defined" in consumer.build().warnings
    producer.commit("# T\n\n^P-1 x\n\n^P-2 x\n")
    producer.build()
    result = consumer.build()
    assert result.warnings == "" and "#P-2" in result.body()


def test_encoding():
    """TST-22, TST-26 (REQ-030): names are data, not paths."""
    from urllib.parse import unquote

    for name in ("main", "feature/x", "../../etc", "ü b", "a%2Fb", ".git", "C:\\x"):
        encoded = encode(name)
        assert unquote(encoded) == name
        assert not set("/\\.:") & set(encoded)


def test_repository_identity():
    """TST-26 (REQ-034)."""
    urls = (
        "git@github.com:Org/repo.git",
        "https://user:token@GitHub.com/Org/repo",
        "ssh://git@github.com/Org/repo.git",
    )
    assert {normalize_url(url) for url in urls} == {"github.com/Org/repo"}
    assert redact("https://user:token@x.org/a") == "https://x.org/a"


@pytest.mark.parametrize(
    ("setting", "code"),
    [
        ('tracey_inventory = "--upload-pack=x"', "invalid_configuration"),
        ('tracey_inventory = "https://127.0.0.1:1/x.git"', "inventory_unavailable"),
    ],
)
def test_unusable_url(site, git, setting, code):
    """TST-24 (REQ-032, REQ-041)."""
    site.conf(setting)
    site.index("# T\n\n^REQ-1 x\n")
    result = site.build()
    assert code in result.codes and ">[REQ-1]<" in result.body()


@pytest.mark.parametrize("identifier", ["123", "2D", "2D-REQ-001", "REQ-" + "0" * 19])
def test_import_rejects_invalid_identifier_bounds(identifier):
    """TST-02, TST-24 (REQ-002, REQ-032): same grammar for imported identities."""
    content = {
        "schema_version": 1,
        "project": "P",
        "branch": "main",
        "default_branch": "main",
        "commit": "abc",
        "committed": "2026-12-27T00:00:00Z",
        "repository": None,
        "artifacts": [
            {"id": identifier, "uri": None, "kind": "paragraph", "title": ""}
        ],
    }
    with pytest.raises(SnapshotError, match="invalid identifier"):
        Snapshot.parse(json.dumps(content).encode(), snapshot_path("P", "main"))


def test_relationship_rows_external_subject_and_target(project):
    """TST-41 (REQ-053): resolve a relationship-only row through the inventory."""
    producer = project("Remote", "# T\n\n^TC-001 Test.\n\n^REQ-001 Requirement.\n")
    assert producer.build(strict=True).statuscode == 0
    consumer = project(
        "Relationships",
        "# Table\n\n| ID | Verifies |\n| --- | --- |\n| TC-001 | REQ-001 |\n",
    )
    html = consumer.build(strict=True)
    assert html.statuscode == 0, html.warnings
    assert "https://docs.example.org/Remote/index.html#TC-001" in html.body()
    result = consumer.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    assert result.edges == {("TC-001", "verifies", "REQ-001")}


def test_tif_reader_prefers_matching_branch_and_format(project, hub):
    """TST-47 (REQ-059): select branch before format; no fallback on corrupt TIF."""
    from pathlib import Path

    producer = project("example", "# T\n\n^LEG-001 Legacy.\n")
    consumer = project("consumer", "# T\n\nREQ-001.\n")
    hub_repo = Repository(str(hub.path), cache=consumer.site.base / "cache-repo")
    head = hub_repo.fetch()
    from sphinx_tracey.model import External

    legacy = Snapshot(
        "example",
        "main",
        "main",
        producer.git(producer.root, "rev-parse", "HEAD"),
        "2026-12-27T00:00:00Z",
        "example.invalid/example",
        (External("LEG-001", "example", "main", "paragraph", "", None),),
    )
    hub_repo.push(
        hub_repo.commit(
            head, snapshot_path("example", "main"), legacy.dumps(), "Legacy writer"
        )
    )
    head = hub_repo.fetch()
    tif_path = ".tracey/snapshots/example/main/index.tracey.json"
    raw = (
        Path(__file__).parents[1] / "fixtures/tif/inventory.tracey.json"
    ).read_bytes()
    snapshot = hub_repo.commit(head, tif_path, raw, "TIF migration candidate")
    hub_repo.push(snapshot)
    result = consumer.build(strict=True)
    assert result.statuscode == 0, result.warnings
    assert "https://example.invalid/docs/index.html#req-001" in result.body()
    head = hub_repo.fetch()
    hub_repo.push(hub_repo.commit(head, tif_path, b"{}", "Invalid TIF"))
    consumer.site.index("# T\n\n^LEG-002 Uses LEG-001.\n")
    result = consumer.build()
    assert "inventory_unavailable" in result.warnings
    assert "LEG-001 is not defined" in result.warnings


def test_tif_publication_projection_is_local_and_private(project):
    """TST-47 (REQ-059): automatic publication strips content and imported facts."""
    from sphinx_tracey.tif import load, validate
    from sphinx_tracey.tif_export import inventory_projection

    upstream = project("Upstream", "# Secret title ^SYS-001\n\nPrivate text.\n")
    upstream.build(strict=True)
    local = project("Local", "# Secret title ^REQ-001\n\nVerifies SYS-001.\n")
    local.git(
        local.root, "remote", "set-url", "origin", "https://example.invalid/Local.git"
    )
    result = local.build("tracey", strict=True)
    model = load(result.out / "index.tracey.json")
    publication = inventory_projection(model)
    validate(publication)
    assert publication["purpose"] == "inventory"
    assert publication["selection"]["complete"]
    assert {a["identity"]["id"] for a in publication["items"]} == {"REQ-001"}
    assert "build" not in publication
    assert "Secret title" not in json.dumps(publication)
    assert "phrase" not in json.dumps(publication)
    assert {e["target"]["project"] for e in publication["relationships"]} == {
        "Upstream"
    }
    assert all(o["declaringProject"] == "Local" for o in publication["occurrences"])


def test_migrate_legacy_atomically(project, hub):
    """TST-47: eligible publication replaces its legacy file in one commit."""
    producer = project("P", "# Root ^REQ-001\n\nPrivate content.\n")
    producer.git(
        producer.root, "remote", "set-url", "origin", "https://example.invalid/P.git"
    )
    commit = producer.git(producer.root, "rev-parse", "HEAD")
    repo = Repository(str(hub.path), cache=producer.site.base / "seed")
    repo.fetch()
    old = snapshot_path("P", "main")
    prior = Snapshot(
        "P", "main", "main", commit, "2026-12-27T00:00:00Z", "example.invalid/P", ()
    )
    repo.push(repo.commit(None, old, prior.dumps(), "Legacy writer"))
    old_head = hub.head()
    result = producer.build(strict=True)
    assert result.statuscode == 0, result.warnings
    assert hub.files() == [".tracey/snapshots/P/main/index.tracey.json"]
    assert producer.git(hub.path, "rev-parse", "HEAD^") == old_head
    model = json.loads(
        producer.git(
            hub.path, "show", "HEAD:.tracey/snapshots/P/main/index.tracey.json"
        )
    )
    assert model["purpose"] == "inventory"
    assert "Private content" not in json.dumps(model)


def test_distributed_tif_evidence_backlinks_and_no_republication(project, hub):
    """TST-47: local and external edges share identity but not authorship."""
    from sphinx_tracey.tif import load, verify_source_bytes

    req = project(
        "Requirements",
        "# Requirements\n\n^REQ-001 Statement.\n\n```{tracey-index}\n:family: REQ\n:columns: id,incoming\n```\n",
    )
    assert req.build(strict=True).statuscode == 0
    test = project("Tests", "# Tests\n\n^TC-001 Verifies REQ-001.\n")
    assert test.build(strict=True).statuscode == 0
    authored = hub.snapshot("Tests")
    assert authored["selection"]["externalProjects"][0]["format"] == "tif"
    occurrence = next(o for o in authored["occurrences"] if o["target"] == "REQ-001")
    assert occurrence["resolvedVersion"]["revisionId"] == req.git(
        req.root, "rev-parse", "HEAD"
    )
    result = req.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    model = load(result.out / "index.tracey.json")
    assert model["selection"]["complete"]
    assert {a["identity"]["project"] for a in model["items"]} == {
        "Requirements",
        "Tests",
    }
    edge = next(e for e in model["relationships"] if e["type"] == "verifies")
    assert edge["source"] == {"project": "Tests", "id": "TC-001"}
    assert edge["target"] == {"project": "Requirements", "id": "REQ-001"}
    assert {e["declaringProject"] for e in edge["evidence"]} == {"Tests"}
    assert {o["declaringProject"] for o in model["occurrences"]} == {"Tests"}
    source_states = verify_source_bytes(model, req.root)
    assert set(source_states.values()) == {"verified", "unavailable"}
    html = req.build(strict=True)
    assert "https://docs.example.org/Tests/index.html#TC-001" in html.body()
    published = hub.snapshot("Requirements")
    assert [a["identity"]["id"] for a in published["items"]] == ["REQ-001"]
    assert not published["relationships"] and not published["occurrences"]
    assert len(published["sources"]) == 1


def test_historical_target_version_remains_separate(project, hub):
    """TST-47: a historical target remains a claim, not verified current evidence."""
    from sphinx_tracey.tif import load

    req = project("R", "# Root\n\n^REQ-001 Old.\n")
    req.build(strict=True)
    old = req.git(req.root, "rev-parse", "HEAD")
    test = project("T", "# Root\n\n^TC-001 verifies REQ-001.\n")
    test.build(strict=True)
    req.commit("# Root\n\n^REQ-001 Revised.\n")
    result = req.build("tracey", strict=True)
    assert result.statuscode == 0, result.warnings
    model = load(result.out / "index.tracey.json")
    assert not model["selection"]["complete"]
    assert model["validity"] == "unknown"
    foreign = next(o for o in model["occurrences"] if o["declaringProject"] == "T")
    assert foreign["resolvedVersion"]["revisionId"] == old
    assert model["versionControlProvenance"][0]["revisionId"] != old
    assert any(d["code"] == "tracey.inventory_incomplete" for d in model["diagnostics"])
    assert req.build(strict=True).statuscode == 0
    assert not hub.snapshot("R")["relationships"]


def test_unreadable_tif_path_blocks_legacy_fallback(project, hub, git):
    """TST-47: a non-regular TIF entry is present and must not be skipped."""
    from sphinx_tracey.git import git as raw_git
    from sphinx_tracey.model import External

    producer = project("P", "# Root\n\n^REQ-001 First.\n")
    repo = Repository(str(hub.path), cache=producer.site.base / "seed")
    repo.fetch()
    head = producer.git(producer.root, "rev-parse", "HEAD")
    legacy = Snapshot(
        "P",
        "main",
        "main",
        head,
        "2026-12-27T00:00:00Z",
        "example.invalid/P",
        (External("REQ-001", "P", "main", "paragraph", "", None),),
    )
    prior = repo.commit(None, snapshot_path("P", "main"), legacy.dumps(), "Legacy")
    # Use an actual Git symlink entry rather than an OS symlink; portable on Windows.
    index = {"GIT_INDEX_FILE": str(producer.site.base / "symlink-index")}
    raw_git("read-tree", prior, cwd=repo.path, env=index)
    blob = (
        raw_git("hash-object", "-w", "--stdin", data=b"snapshot.json", cwd=repo.path)
        .decode()
        .strip()
    )
    raw_git(
        "update-index",
        "--add",
        "--cacheinfo",
        f"120000,{blob},{tif_path('P', 'main')}",
        cwd=repo.path,
        env=index,
    )
    tree = raw_git("write-tree", cwd=repo.path, env=index).decode().strip()
    new = (
        raw_git(
            *repo.identity(),
            "commit-tree",
            tree,
            "-p",
            prior,
            "-m",
            "Untrusted symlink",
            cwd=repo.path,
        )
        .decode()
        .strip()
    )
    repo.push(new)
    consumer = project("C", "# Root\n\n^REQ-002 Refers to REQ-001.\n")
    result = consumer.build()
    assert "inventory_unavailable" in result.codes
    assert "REQ-001 is not defined" in result.warnings


def test_distributed_duplicate_edges_preserve_distinct_authorship(project, hub):
    """TST-47: independent declarations deduplicate the edge, never the evidence."""
    from sphinx_tracey.tif import load

    req = project("R", "# Root\n\n^REQ-001 Requirement.\n")
    req.build(strict=True)
    test = project("T", "# Root\n\n^TC-001 Verifies REQ-001.\n")
    test.build(strict=True)
    report = project(
        "Report", "# Root\n\n| ID | Verifies |\n| --- | --- |\n| TC-001 | REQ-001 |\n"
    )
    assert report.build(strict=True).statuscode == 0
    published = hub.snapshot("Report")
    assert not published["items"]
    assert {
        e["declaringProject"]
        for row in published["relationships"]
        for e in row["evidence"]
    } == {"Report"}
    result = req.build("tracey", strict=True)
    model = load(result.out / "index.tracey.json")
    edges = [e for e in model["relationships"] if e["type"] == "verifies"]
    assert len(edges) == 1
    assert {e["declaringProject"] for e in edges[0]["evidence"]} == {"Report", "T"}
    occurrences = {o["id"]: o for o in model["occurrences"]}
    evidence = next(
        e for e in edges[0]["evidence"] if e["declaringProject"] == "Report"
    )
    assert occurrences[evidence["subjectOccurrence"]]["resolvedVersion"][
        "revisionId"
    ] == test.git(test.root, "rev-parse", "HEAD")


@pytest.mark.pdf
def test_distributed_backlink_compiled_pdf(project):
    """TST-47: a generated cross-project backlink is an actual PDF URI link."""
    import os

    from pypdf import PdfReader
    from test_rendering import compile_pdf

    if not (shutil.which("latexmk") and shutil.which("pdflatex")):
        if os.environ.get("TRACEY_REQUIRE_PDF"):
            pytest.fail("TinyTeX required")
        pytest.skip("needs latexmk and pdflatex")
    req = project(
        "R",
        "# Root\n\n^REQ-001 Requirement.\n\n```{tracey-index}\n:id: REQ-001\n:columns: id,incoming\n```\n",
    )
    req.build(strict=True)
    test = project("T", "# Root\n\n^TC-001 Verifies REQ-001.\n")
    test.build(strict=True)
    result = req.build("latex", strict=True)
    assert result.statuscode == 0, result.warnings
    tex = next(result.out.glob("*.tex"))
    reader = PdfReader(compile_pdf(result.out, tex.stem))
    actions = [
        ref.get_object().get("/A") for p in reader.pages for ref in p.get("/Annots", [])
    ]
    assert any(
        a and a.get("/URI") == "https://docs.example.org/T/index.html#TC-001"
        for a in actions
    )


def test_concurrent_tif_publications(project, hub, tmp_path):
    """TST-47: competing TIF writers preserve every unrelated publication."""
    from sphinx_tracey.git import SourceContext
    from sphinx_tracey.tif import dumps, load
    from sphinx_tracey.tif_export import inventory_projection

    items = [
        project(name, f"# Root\n\n^{name}-001 Statement.\n")
        for name in ("AA", "BB", "CC")
    ]
    prepared = []
    for item in items:
        result = item.build("tracey", strict=True)
        publication = inventory_projection(load(result.out / "index.tracey.json"))
        prepared.append(
            Snapshot.parse_tif(dumps(publication).encode(), tif_path(item.name, "main"))
        )
    errors = []

    def upload(item, snapshot):
        repository = Repository(str(hub.path), tmp_path / f"writer-{item.name}")
        sync = Synchronizer(
            str(hub.path), item.name, SourceContext.discover(item.root), repository
        )
        try:
            assert sync.upload(snapshot)
        except Exception as exc:
            errors.append(exc)

    threads = [
        threading.Thread(target=upload, args=(item, snapshot))
        for item, snapshot in zip(items, prepared, strict=True)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert not errors
    assert hub.files() == [tif_path(item.name, "main") for item in items]
    assert all(hub.snapshot(item.name)["purpose"] == "inventory" for item in items)


def test_matching_legacy_branch_excludes_tif_default(project, hub):
    """TST-47: format preference does not supersede exclusive branch selection."""
    from sphinx_tracey.model import External

    producer = project("P", "# Root\n\n^REQ-001 Main.\n")
    producer.build(strict=True)
    repo = Repository(str(hub.path), cache=producer.site.base / "seed")
    head = repo.fetch()
    old = Snapshot(
        "P",
        "feature",
        "main",
        producer.git(producer.root, "rev-parse", "HEAD"),
        "2026-12-27T00:00:00Z",
        "example.invalid/P",
        (
            External(
                "REQ-002",
                "P",
                "feature",
                "paragraph",
                "",
                "https://example.invalid/feature#REQ-002",
            ),
        ),
    )
    repo.push(
        repo.commit(head, snapshot_path("P", "feature"), old.dumps(), "Legacy feature")
    )
    consumer = project("C", "# Root\n\n^REQ-003 Refers to REQ-002 and REQ-001.\n")
    consumer.branch("feature")
    result = consumer.build("tracey")
    assert result.codes == ["3:undefined_reference"]
    assert "REQ-001 is not defined" in result.warnings
    assert result.ids["REQ-002"] == "paragraph"


@pytest.mark.parametrize("order", [("en", "de"), ("de", "en")])
def test_localized_inventory_destinations(project, hub, order):
    """TST-39 (REQ-051): same revision, independent localized destinations."""
    from sphinx_tracey.tif import semantic_projection

    producer = project("product", "# Root\n\n^REQ-001 Statement.\n")
    producer.site.put("conf.py", producer.site.read("conf.py") + b'\nlanguage = "en"\n')
    producer.commit()
    for lang in order:
        result = producer.build(
            overrides={
                "language": lang,
                "html_baseurl": f"https://docs.example.org/{lang}/",
            },
            name=lang,
            strict=True,
        )
        assert not result.warnings
    snapshot = hub.snapshot("product")
    assert snapshot["project"]["sourceLanguage"] == "en"
    assert {d["language"] for d in snapshot["destinations"]} == {"en", "de"}
    before = hub.head()
    producer.build("gettext", strict=True)
    assert hub.head() == before
    for lang, expected in (("de", "de"), ("en", "en"), ("fr", "en")):
        consumer = project(f"consumer-{lang}", "# Root\n\nSee REQ-001.\n")
        result = consumer.build(overrides={"language": lang}, strict=True)
        assert (
            f"https://docs.example.org/{expected}/index.html#REQ-001" in result.body()
        )
    producer.commit("# Root\n\n^REQ-001 New source.\n")
    producer.build(overrides={"language": "de"}, name="new", strict=True)
    updated = hub.snapshot("product")
    assert {d["language"] for d in updated["destinations"]} == {"de"}
    assert semantic_projection(updated) != semantic_projection(snapshot)


def test_concurrent_localized_publication(project, hub, tmp_path):
    """TST-39: independent Git caches retain both languages on the same revision."""
    from sphinx_tracey.git import SourceContext
    from sphinx_tracey.tif import dumps, load
    from sphinx_tracey.tif_export import inventory_projection

    item = project("P", "# Root\n\n^REQ-001 Statement.\n")
    prepared = []
    for lang in ("en", "de"):
        result = item.build(
            "tracey", name=lang, overrides={"language": lang}, strict=True
        )
        publication = inventory_projection(load(result.out / "index.tracey.json"))
        publication["destinations"] = [
            {
                "item": {"project": "P", "id": "REQ-001"},
                "language": lang,
                "builder": "html",
                "uri": f"https://example.org/{lang}/#REQ-001",
            }
        ]
        prepared.append(
            Snapshot.parse_tif(dumps(publication).encode(), tif_path("P", "main"))
        )
    errors = []

    def upload(index):
        sync = Synchronizer(
            str(hub.path),
            "P",
            SourceContext.discover(item.root),
            Repository(str(hub.path), tmp_path / f"writer-{index}"),
        )
        try:
            assert sync.upload(prepared[index])
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=upload, args=(i,)) for i in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert not errors
    assert {d["language"] for d in hub.snapshot("P")["destinations"]} == {"en", "de"}


@pytest.mark.parametrize("default_branch", ["develop", "main"])
def test_fallback_requires_consistent_default_declarations(
    project, hub, default_branch
):
    """TST-47: a fallback uses only an unambiguous declared default snapshot."""
    from sphinx_tracey.model import External

    producer = project("P", "# Root\n\n^REQ-001 Main.\n")
    assert producer.build(strict=True).statuscode == 0
    repo = Repository(str(hub.path), cache=producer.site.base / "seed")
    feature = Snapshot(
        "P",
        "feature",
        default_branch,
        producer.git(producer.root, "rev-parse", "HEAD"),
        "2026-12-27T00:00:00Z",
        "example.invalid/P",
        (External("REQ-002", "P", "feature", "paragraph", "", None),),
    )
    repo.push(
        repo.commit(
            repo.fetch(),
            snapshot_path("P", "feature"),
            feature.dumps(),
            "Legacy feature",
        )
    )
    consumer = project("C", "# Root\n\n^REQ-003 Refers to REQ-001.\n")
    consumer.branch("other")
    result = consumer.build("tracey")
    if default_branch == "develop":
        assert "inventory_unavailable" in result.codes
        assert "REQ-001" not in result.ids
    else:
        assert "inventory_unavailable" not in result.codes
        assert "REQ-001" in result.ids


def test_invalid_declared_default_is_not_an_absent_snapshot(project, hub):
    """TST-47: an invalid declared default must remain invalid, not missing."""
    from sphinx_tracey.tif import load

    producer = project("P", "# Root\n\n^REQ-001 Main.\n")
    assert producer.build(strict=True).statuscode == 0
    producer.branch("feature")
    producer.commit("# Root\n\n^REQ-002 Feature.\n")
    assert producer.build(strict=True).statuscode == 0
    repo = Repository(str(hub.path), cache=producer.site.base / "seed")
    repo.push(
        repo.commit(repo.fetch(), tif_path("P", "main"), b"{}", "Invalid default")
    )
    consumer = project("C", "# Root\n\n^REQ-003 Refers to REQ-002.\n")
    consumer.branch("other")
    result = consumer.build("tracey")
    assert "inventory_unavailable" in result.codes
    model = load(result.out / "index.tracey.json")
    assert model["selection"]["externalProjects"] == [
        {
            "id": "P",
            "branch": "main",
            "status": "invalid",
            "inventoryInputs": [model["selection"]["inventoryInputs"][0]["id"]],
        }
    ]
    assert not model["selection"]["complete"]
    assert "REQ-002" not in result.ids
    consumer.branch("feature")
    result = consumer.build("tracey")
    assert "inventory_unavailable" not in result.codes
    assert "REQ-002" in result.ids


def test_distributed_independent_analysis(project, hub):
    """TST-49 (REQ-062): real independent cross-project TIF, stale evidence."""
    from decimal import Decimal

    from sphinx_tracey.analysis import Analysis, Query, Selection, assess
    from sphinx_tracey.tif import load

    req = project("System", "# Root\n\n^SYS-001 Requirement.\n\n^SYS-002 Orphan.\n")
    assert req.build(strict=True).statuscode == 0
    software = project("Software", "# Root\n\n^SW-001 Satisfies SYS-001.\n")
    assert software.build(strict=True).statuscode == 0
    test = project("Test", "# Root\n\n^TC-001 Verifies SW-001.\n")
    assert test.build(strict=True).statuscode == 0
    query = Query(
        Selection(families=("SYS",), projects=("System",)),
        Selection(families=("TC",), projects=("Test",)),
        types=("satisfies", "verifies"),
        direction="backward",
        max_depth=2,
    )
    exported = req.build("tracey", strict=True)
    assert exported.statuscode == 0, exported.warnings
    result = Analysis(load(exported.out / "index.tracey.json")).query(query)
    assert result["status"] == "complete"
    assert assess(result, Decimal(50)) == "pass"
    assert result["orphans"] == [{"project": "System", "id": "SYS-002"}]
    assert [s["source"]["project"] for s in result["paths"][0]["steps"]] == [
        "Software",
        "Test",
    ]
    assert [
        s["evidence"][0]["declaringProject"] for s in result["paths"][0]["steps"]
    ] == [
        "Software",
        "Test",
    ]

    req.commit("# Root\n\n^SYS-001 Changed requirement.\n\n^SYS-002 Orphan.\n")
    exported = req.build("tracey", strict=True)
    assert exported.statuscode == 0, exported.warnings
    result = Analysis(load(exported.out / "index.tracey.json")).query(query)
    assert result["status"] == "unknown"
    assert assess(result, Decimal(0)) == "unknown"


def test_vocabulary_resource_publication(project, hub):
    """TST-51 (REQ-064): uncommitted vocabulary cannot publish authored claims."""
    p = project("Vocabulary", "# Title\n\n^REQ-1 One. Supports REQ-2.\n\n^REQ-2 Two.\n")
    with (p.root / "conf.py").open("a", encoding="utf-8") as file:
        file.write('\ntracey_vocabulary = {"files": ["custom.yaml"]}\n')
    p.site.put("custom.yaml", "relationships: supports\n")
    p.commit()
    assert p.build(strict=True).statuscode == 0
    before = hub.head()
    p.site.put("custom.yaml", "relationships: enables\n")
    result = p.build()
    assert "is not committed" in result.status
    assert hub.head() == before


def test_explorer_distributed_destinations(project):
    """TST-53 (REQ-066): link the selected qualified local and foreign identities."""
    from test_explorer import payload

    req = project("Requirements", "# Requirements\n\n^REQ-001 Statement.\n")
    assert req.build(strict=True).statuscode == 0
    test = project(
        "Tests",
        "# Tests\n\n^TC-001 Verifies REQ-001.\n\n```{tracey-explorer}\n```\n",
    )
    result = test.build(strict=True)
    assert result.statuscode == 0, result.warnings
    data = payload(result.body())
    assert {
        (entry["identity"]["project"], entry["identity"]["id"]): entry["href"]
        for entry in data["presentation"]
    } == {
        (
            "Requirements",
            "REQ-001",
        ): "https://docs.example.org/Requirements/index.html#REQ-001",
        ("Tests", "TC-001"): "#TC-001",
    }


def test_federated_read_only_consumption(make_site, git, tmp_path):
    """TST-54 (REQ-068): two independent inventories resolve without publication."""
    handbook = Hub(tmp_path / "handbook.git", git)
    supplier = Hub(tmp_path / "supplier.git", git)
    for inventory, name, identifier in (
        (handbook, "Handbook", "GUIDE-001"),
        (supplier, "Supplier", "SUP-001"),
    ):
        producer = Project(
            make_site, git, inventory, name, f"# T\n\n^{identifier} text\n"
        )
        producer.site.conf(
            f'project = "{name}"\ntracey_inventory = {str(inventory.path)!r}\n'
            f'html_baseurl = "https://docs.example.org/{name}/"\n'
        )
        producer.commit()
        producer.build(strict=True)
        assert inventory.ids(name) == [identifier]
    before = handbook.head(), supplier.head()
    consumer = Project(
        make_site,
        git,
        handbook,
        "Product",
        "# T\n\n^REQ-001 Uses GUIDE-001 and SUP-001.\n",
    )
    consumer.site.conf(
        'project = "Product"\n'
        f"tracey_inventory = {[str(handbook.path), str(supplier.path)]!r}\n"
        'html_baseurl = "https://docs.example.org/Product/"\n'
    )
    consumer.commit()
    result = consumer.build(strict=True)
    assert (
        'href="https://docs.example.org/Handbook/index.html#GUIDE-001"' in result.body()
    )
    assert (
        'href="https://docs.example.org/Supplier/index.html#SUP-001"' in result.body()
    )
    assert (handbook.head(), supplier.head()) == before
    model = json.loads(
        (consumer.build("tracey", strict=True).out / "index.tracey.json").read_text()
    )
    assert model["schemaVersion"] == 2
    inputs = model["selection"]["inventoryInputs"]
    assert {i["revisionId"] for i in inputs} == set(before)
    assert all(i["status"] == "current" and not i["publish"] for i in inputs)
    external = model["selection"]["externalProjects"]
    assert {p["id"] for p in external} == {"Handbook", "Supplier"}
    assert {w for p in external for w in p["inventoryInputs"]} == {
        i["id"] for i in inputs
    }
    assert model["selection"]["complete"]


@pytest.mark.parametrize(
    "obsolete", [None, "", "https://example.invalid/inventory.git"]
)
@pytest.mark.parametrize("with_new", [False, True])
def test_obsolete_inventory_setting_rejected_before_access(
    site, monkeypatch, obsolete, with_new
):
    """TST-54 (REQ-068): obsolete configuration fails closed, not as disabled."""

    def forbidden(*args, **kwargs):
        pytest.fail("invalid configuration accessed an inventory")

    monkeypatch.setattr(Repository, "fetch", forbidden)
    site.conf(
        f"tracey_inventory_url = {obsolete!r}\n"
        + ("tracey_inventory = []\n" if with_new else "")
    )
    site.index("# T\n\n^REQ-001 text\n")
    result = site.build()
    assert "invalid_configuration" in result.codes
    assert "tracey_inventory" in result.warnings


@pytest.mark.parametrize(
    "value", [None, {"publish": "valid.git", "consume": [7]}, ["--upload-pack=x"]]
)
def test_invalid_federation_has_no_access(site, monkeypatch, value):
    """TST-54 (REQ-068): total configuration validation occurs before access."""
    monkeypatch.setattr(
        Repository, "fetch", lambda *a: pytest.fail("unexpected Git access")
    )
    site.conf(f"tracey_inventory = {value!r}\n")
    site.index("# T\n\n^REQ-001 text\n")
    assert "invalid_configuration" in site.build().codes


def test_federated_publication_isolated_and_stale_fail_closed(make_site, git, tmp_path):
    """TST-54: publish local authority only, and refuse partial federation."""
    handbook = Hub(tmp_path / "handbook.git", git)
    supplier = Hub(tmp_path / "supplier.git", git)
    product = Hub(tmp_path / "product.git", git)
    for inventory, name, identifier in (
        (handbook, "Handbook", "GUIDE-001"),
        (supplier, "Supplier", "SUP-001"),
    ):
        Project(make_site, git, inventory, name, f"# T\n\n^{identifier} text\n").build(
            strict=True
        )
    before = handbook.head(), supplier.head()
    consumer = Project(
        make_site,
        git,
        product,
        "Product",
        "# T\n\n^REQ-001 Satisfies GUIDE-001 and SUP-001.\n",
    )
    config = {
        "publish": str(product.path),
        "consume": [str(handbook.path), str(supplier.path)],
    }
    consumer.site.conf(
        f'project = "Product"\ntracey_inventory = {config!r}\n'
        'html_baseurl = "https://docs.example.org/Product/"\n'
    )
    consumer.commit()
    consumer.build(strict=True)
    assert (handbook.head(), supplier.head()) == before
    published = product.snapshot("Product")
    assert published["schemaVersion"] == 1
    assert "inventoryInputs" not in json.dumps(published)
    assert product.ids("Product") == ["REQ-001"]
    assert {edge["target"]["id"] for edge in published["relationships"]} == {
        "GUIDE-001",
        "SUP-001",
    }
    product_before = product.head()
    shutil.move(str(supplier.path), str(tmp_path / "offline.git"))
    consumer.commit("# T\n\n^REQ-001 Satisfies GUIDE-001 and SUP-001. Revised.\n")
    consumer.build()
    assert product.head() == product_before
    assert handbook.head() == before[0]
    model = json.loads((consumer.build("tracey").out / "index.tracey.json").read_text())
    assert not model["selection"]["complete"]
    assert {p["id"]: p["status"] for p in model["selection"]["externalProjects"]} == {
        "Handbook": "selected",
        "Supplier": "stale",
    }


def test_federated_duplicate_and_conflicting_snapshots(make_site, git, tmp_path):
    """TST-54: identical snapshots retain all witnesses; conflicts have no winner."""
    first = Hub(tmp_path / "first.git", git)
    second = Hub(tmp_path / "second.git", git)
    producer = Project(make_site, git, first, "Handbook", "# T\n\n^GUIDE-001 text\n")
    producer.build(strict=True)
    git(
        second.path,
        "fetch",
        "--quiet",
        str(first.path),
        "refs/heads/main:refs/heads/main",
    )
    consumer = Project(make_site, git, first, "Product", "# T\n\nSee GUIDE-001.\n")
    config = [str(first.path), str(second.path)]
    consumer.site.conf(f'project = "Product"\ntracey_inventory = {config!r}\n')
    consumer.commit()

    def model():
        return json.loads(
            (consumer.build("tracey").out / "index.tracey.json").read_text()
        )

    selected = model()["selection"]["externalProjects"]
    assert len(selected) == 1 and selected[0]["status"] == "selected"
    assert len(selected[0]["inventoryInputs"]) == 2
    producer.site.conf(
        f'project = "Handbook"\ntracey_inventory = {str(second.path)!r}\n'
        'html_baseurl = "https://docs.example.org/Handbook/"\n'
    )
    producer.commit("# T\n\n^GUIDE-001 changed\n")
    producer.build(strict=True)
    result = consumer.build()
    assert "inventory_conflict" in result.codes
    assert (
        'href="https://docs.example.org/Handbook/index.html#GUIDE-001"'
        not in result.body()
    )
    selection = model()["selection"]
    assert not selection["complete"]
    assert selection["externalProjects"][0]["status"] == "invalid"
    consumer.site.conf(f'project = "Product"\ntracey_inventory = {config[::-1]!r}\n')
    assert model()["selection"] == selection


def test_federated_allocation_and_input_changes(make_site, git, tmp_path):
    """TST-54: all current inputs reserve slots; stale inputs block edits."""
    from sphinx_tracey import cli

    first = Hub(tmp_path / "first.git", git)
    second = Hub(tmp_path / "second.git", git)
    Project(make_site, git, first, "A", "# T\n\n^X-0041 Text.\n").build(strict=True)
    Project(make_site, git, second, "B", "# T\n\n^X-0099 Text.\n").build(strict=True)
    consumer = Project(make_site, git, first, "C", "# T\n\n^X-000 Text.\n")
    config = [str(first.path), str(second.path)]
    consumer.site.conf(f'project = "C"\ntracey_inventory = {config!r}\n')
    consumer.commit()
    head = first.head(), second.head()
    assert cli.main(["allocate", str(consumer.root)]) == 0
    assert b"^X-0100" in consumer.site.read()
    assert (first.head(), second.head()) == head
    consumer.commit("# T\n\n^C-001 X-0041 and X-0099.\n")
    assert consumer.build(strict=True).statuscode == 0
    # Change the input set without clearing Sphinx's cached environment.
    consumer.site.conf(f'project = "C"\ntracey_inventory = {[str(first.path)]!r}\n')
    result = consumer.build()
    assert "X-0099 is not defined" in result.warnings
    assert "#X-0041" in result.body() and "#X-0099" not in result.body()
    consumer.site.conf(f'project = "C"\ntracey_inventory = {config!r}\n')
    assert consumer.build(strict=True, jobs=2).statuscode == 0
    shutil.move(str(second.path), str(tmp_path / "offline.git"))
    consumer.commit("# T\n\n^X-000 Text.\n")
    before = consumer.site.read()
    assert cli.main(["allocate", str(consumer.root)]) != 0
    assert cli.main(["allocate", "--dry-run", str(consumer.root)]) != 0
    assert consumer.site.read() == before and first.head() == head[0]


def test_federated_one_way_analysis_and_no_transitive_access(
    make_site, git, tmp_path, monkeypatch
):
    """TST-54: explicit analysis inputs, no reverse or transitive fetches."""
    from sphinx_tracey.analysis import Analysis, Query, Selection
    from sphinx_tracey.tif import load, semantic_projection

    handbook = Hub(tmp_path / "handbook.git", git)
    product = Hub(tmp_path / "product.git", git)
    guide = Project(make_site, git, handbook, "Handbook", "# T\n\n^GUIDE-001 Rule.\n")
    item = Project(
        make_site, git, product, "Product", "# T\n\n^REQ-001 Satisfies GUIDE-001.\n"
    )
    item.site.conf(
        'project = "Product"\n'
        f'tracey_inventory = {{"publish": {str(product.path)!r}, "consume": [{str(handbook.path)!r}]}}\n'
        'html_baseurl = "https://docs.example.org/Product/"\n'
    )
    item.commit()
    fetched = []
    original = Repository.fetch

    def track(repo):
        fetched.append(repo.url)
        return original(repo)

    monkeypatch.setattr(Repository, "fetch", track)
    # The upstream project publishes independently, before the product exists.
    guide.build(strict=True)
    assert set(fetched) == {str(handbook.path)}
    guide_head = handbook.head()
    fetched.clear()
    item.build(strict=True)
    assert set(fetched) == {str(handbook.path), str(product.path)}
    assert handbook.head() == guide_head
    product_head = product.head()
    analyst = Project(make_site, git, product, "Analyst", "# T\n\nAnalysis context.\n")
    analyst.site.conf(
        f'project = "Analyst"\ntracey_inventory = {[str(product.path)]!r}\n'
    )
    analyst.commit()
    fetched.clear()
    partial = load(analyst.build("tracey").out / "index.tracey.json")
    assert set(fetched) == {str(product.path)}
    assert not partial["selection"]["complete"]
    assert {a["identity"]["id"] for a in partial["items"]} == {"REQ-001"}
    inputs = [str(handbook.path), str(product.path)]
    analyst.site.conf(f'project = "Analyst"\ntracey_inventory = {inputs!r}\n')
    analyst.commit()
    fetched.clear()
    full = load(analyst.build("tracey", strict=True).out / "index.tracey.json")
    assert set(fetched) == set(inputs)
    query = Query(
        Selection(ids=("GUIDE-001",)),
        Selection(ids=("REQ-001",)),
        types=("satisfies",),
        direction="backward",
    )
    report = Analysis(full).query(query)
    assert report["status"] == "complete" and len(report["paths"]) == 1
    assert (
        report["paths"][0]["steps"][0]["evidence"][0]["declaringProject"] == "Product"
    )
    clean = load(
        analyst.build("tracey", strict=True, fresh=True, jobs=2).out
        / "index.tracey.json"
    )
    assert semantic_projection(full) == semantic_projection(clean)
    assert (handbook.head(), product.head()) == (guide_head, product_head)


def test_federated_branch_selection_and_global_collisions(make_site, git, tmp_path):
    """TST-54: independent fallback and global exact/numbered-slot conflicts."""
    first = Hub(tmp_path / "first.git", git)
    second = Hub(tmp_path / "second.git", git)
    a = Project(make_site, git, first, "A", "# T\n\n^A-001 Default.\n")
    a.build(strict=True)
    a.branch("feature")
    a.commit("# T\n\n^A-002 Matching.\n\n^SHARED-001 Text.\n\n^X-001 Text.\n")
    a.build(strict=True)
    b = Project(
        make_site,
        git,
        second,
        "B",
        "# T\n\n^B-001 Default.\n\n^SHARED-001 Text.\n\n^X_1 Text.\n",
    )
    b.build(strict=True)
    consumer = Project(
        make_site, git, first, "C", "# T\n\nSee A-001, A-002, B-001 and SHARED-001.\n"
    )
    consumer.site.conf(
        f'project = "C"\ntracey_inventory = {[str(second.path), str(first.path)]!r}\n'
    )
    consumer.commit()
    consumer.branch("feature")
    before = first.head(), second.head()
    result = consumer.build()
    assert {"inventory_conflict", "duplicate_number"} <= set(result.codes)
    assert "A-001 is not defined" in result.warnings
    assert "#A-002" in result.body() and "#B-001" in result.body()
    assert "#SHARED-001" not in result.body()
    model = json.loads((consumer.build("tracey").out / "index.tracey.json").read_text())
    assert model["validity"] == "invalid" and not model["selection"]["complete"]
    assert {p["id"]: p["branch"] for p in model["selection"]["externalProjects"]} == {
        "A": "feature",
        "B": "main",
    }
    assert (first.head(), second.head()) == before


def test_federated_unavailable_empty_and_invalid_inputs(
    make_site, git, tmp_path, monkeypatch
):
    """TST-54: failed inputs remain distinct and cannot authorize publication."""
    from sphinx_tracey.git import GitError

    current = Hub(tmp_path / "current.git", git)
    empty = Hub(tmp_path / "empty.git", git)
    invalid = Hub(tmp_path / "invalid.git", git)
    destination = Hub(tmp_path / "destination.git", git)
    Project(make_site, git, current, "A", "# T\n\n^A-001 Text.\n").build(strict=True)
    Project(make_site, git, invalid, "B", "# T\n\n^B-001 Text.\n").build(strict=True)
    repo = Repository(str(invalid.path))
    repo.push(repo.commit(repo.fetch(), tif_path("B", "main"), b"{}", "Invalid"))
    secret_locator = "https://user:example-secret@example.invalid/inventory.git"
    consumer = Project(make_site, git, destination, "C", "# T\n\n^C-001 See A-001.\n")
    config = {
        "publish": str(destination.path),
        "consume": [
            str(current.path),
            str(empty.path),
            str(invalid.path),
            secret_locator,
        ],
    }
    consumer.site.conf(f'project = "C"\ntracey_inventory = {config!r}\n')
    consumer.commit()
    original = Repository.fetch

    def fetch(repo):
        if repo.url == secret_locator:
            raise GitError("Authentication failed for " + secret_locator)
        return original(repo)

    monkeypatch.setattr(Repository, "fetch", fetch)
    before = current.head(), invalid.head()
    result = consumer.build()
    assert {"inventory_unavailable", "inventory_authentication"} <= set(result.codes)
    assert "example-secret" not in result.warnings
    assert "#A-001" in result.body()
    model_text = (consumer.build("tracey").out / "index.tracey.json").read_text()
    assert "example-secret" not in model_text and secret_locator not in model_text
    model = json.loads(model_text)
    assert not model["selection"]["complete"]
    assert sorted(i["status"] for i in model["selection"]["inventoryInputs"]) == [
        "current",
        "current",
        "empty",
        "empty",
        "unavailable",
    ]
    assert {p["id"]: p["status"] for p in model["selection"]["externalProjects"]} == {
        "A": "selected",
        "B": "invalid",
    }
    assert (current.head(), invalid.head()) == before
    assert destination.files() == [] and empty.files() == []


def test_federated_equivalent_wire_order(make_site, git, tmp_path):
    """TST-54: equivalent set-like TIF records do not create a conflict."""
    from sphinx_tracey.tif import dumps, validate

    first = Hub(tmp_path / "first.git", git)
    second = Hub(tmp_path / "second.git", git)
    producer = Project(
        make_site,
        git,
        first,
        "P",
        "# T\n\n^REQ-001 Text.\n\n^REQ-002 Satisfies REQ-001. See REQ-001.\n",
    )
    producer.build(strict=True)
    data = first.snapshot("P")
    for key in ("items", "occurrences", "destinations"):
        assert len(data[key]) > 1
        data[key].reverse()
    validate(data)
    other = Repository(str(second.path))
    other.push(
        other.commit(
            other.fetch(),
            tif_path("P", "main"),
            dumps(data).encode(),
            "Equivalent ordering",
        )
    )
    consumer = Project(
        make_site, git, first, "C", "# T\n\n^C-001 See REQ-001 and REQ-002.\n"
    )
    consumer.site.conf(
        f'project = "C"\ntracey_inventory = {[str(first.path), str(second.path)]!r}\n'
    )
    consumer.commit()
    assert consumer.build(strict=True).statuscode == 0
    model = json.loads(
        (consumer.build("tracey", strict=True).out / "index.tracey.json").read_text()
    )
    assert model["selection"]["complete"]
    selected = model["selection"]["externalProjects"]
    assert len(selected) == 1 and len(selected[0]["inventoryInputs"]) == 2
    # Destination changes are not merely a reordering of the same publication.
    data["destinations"][0]["uri"] = "https://docs.example.org/other.html#REQ-001"
    validate(data)
    other.push(
        other.commit(
            other.fetch(),
            tif_path("P", "main"),
            dumps(data).encode(),
            "Different destination",
        )
    )
    assert "inventory_conflict" in consumer.build().codes


@pytest.mark.pdf
def test_federated_two_inventory_compiled_pdf(make_site, git, tmp_path, require_pdf):
    """TST-54: two independent inputs yield actual external PDF URI annotations."""
    from pypdf import PdfReader
    from test_rendering import compile_pdf

    first = Hub(tmp_path / "first.git", git)
    second = Hub(tmp_path / "second.git", git)
    Project(make_site, git, first, "A", "# T\n\n^A-001 Text.\n").build(strict=True)
    Project(make_site, git, second, "B", "# T\n\n^B-001 Text.\n").build(strict=True)
    consumer = Project(
        make_site, git, first, "C", "# T\n\n^C-001 See A-001 and B-001.\n"
    )
    consumer.site.conf(
        f'project = "C"\ntracey_inventory = {[str(first.path), str(second.path)]!r}\n'
    )
    consumer.commit()
    before = first.head(), second.head()
    result = consumer.build("latex", strict=True)
    assert result.statuscode == 0, result.warnings
    tex = next(result.out.glob("*.tex"))
    reader = PdfReader(compile_pdf(result.out, tex.stem))
    actions = [
        ref.get_object().get("/A") for p in reader.pages for ref in p.get("/Annots", [])
    ]
    assert {
        "https://docs.example.org/A/index.html#A-001",
        "https://docs.example.org/B/index.html#B-001",
    } <= {a.get("/URI") for a in actions if a and a.get("/URI")}
    assert (first.head(), second.head()) == before


@pytest.mark.parametrize("value", ["omitted", "", [], {}, {"consume": []}])
def test_disabled_inventory_live(site, monkeypatch, value):
    """TST-54: disabled forms cause no Git-inventory access in a live build."""

    def forbidden(*args, **kwargs):
        pytest.fail("disabled configuration accessed an inventory")

    monkeypatch.setattr(Repository, "fetch", forbidden)
    monkeypatch.setattr(Repository, "push", forbidden)
    if value != "omitted":
        site.conf(f"tracey_inventory = {value!r}\n")
    site.index("# T\n\n^REQ-001 Local fact.\n")
    model = json.loads(
        (site.build("tracey", strict=True).out / "index.tracey.json").read_text()
    )
    assert model["schemaVersion"] == 1
    assert "inventoryInputs" not in model["selection"]
    assert site.build(strict=True).statuscode == 0


@pytest.mark.parametrize(
    "kind", ["list", "consume-only", "publish-only", "repeated-publish"]
)
def test_inventory_configuration_authority_live(
    make_site, git, tmp_path, monkeypatch, kind
):
    """TST-54: one normalized input, only explicit forms write."""
    hub = Hub(tmp_path / "hub.git", git)
    producer = Project(make_site, git, hub, "P", "# T\n\n^P-001 Text.\n")
    producer.build(strict=True)
    head = hub.head()
    consumer = Project(make_site, git, hub, "C", "# T\n\n^C-001 Satisfies P-001.\n")
    locator = str(hub.path)
    value = {
        "list": [locator],
        "consume-only": {"consume": [locator]},
        "publish-only": {"publish": locator},
        "repeated-publish": {"publish": locator, "consume": [locator, locator]},
    }[kind]
    consumer.site.conf(
        f'project = "C"\ntracey_inventory = {value!r}\n'
        'html_baseurl = "https://docs.example.org/C/"\n'
    )
    consumer.commit()
    writes = kind in {"publish-only", "repeated-publish"}
    if not writes:
        monkeypatch.setattr(
            Repository, "push", lambda *a: pytest.fail("read-only input was pushed")
        )
    assert consumer.build(strict=True).statuscode == 0
    inputs = json.loads(
        (consumer.build("tracey", strict=True).out / "index.tracey.json").read_text()
    )["selection"]["inventoryInputs"]
    assert len(inputs) == 1 and inputs[0]["publish"] is writes
    assert (hub.head() != head) is writes


def test_federated_missing_remote_head_preserves_cache(make_site, git, tmp_path):
    """TST-54: missing HEAD with existing refs is unavailable, not empty."""
    supplier = Hub(tmp_path / "supplier.git", git)
    destination = Hub(tmp_path / "destination.git", git)
    Project(make_site, git, supplier, "A", "# T\n\n^A-001 Text.\n").build(strict=True)
    consumer = Project(make_site, git, destination, "C", "# T\n\n^C-001 See A-001.\n")
    config = {"publish": str(destination.path), "consume": [str(supplier.path)]}
    consumer.site.conf(
        f'project = "C"\ntracey_inventory = {config!r}\n'
        'html_baseurl = "https://docs.example.org/C/"\n'
    )
    consumer.commit()
    consumer.build(strict=True)
    before = destination.head(), supplier.head()
    git(supplier.path, "symbolic-ref", "HEAD", "refs/heads/nonexistent")
    consumer.commit("# T\n\n^C-001 See A-001. Revised.\n")
    result = consumer.build()
    assert "inventory_stale" in result.codes
    assert "https://docs.example.org/A/index.html#A-001" in result.body()
    model = json.loads((consumer.build("tracey").out / "index.tracey.json").read_text())
    assert not model["selection"]["complete"]
    assert sorted(i["status"] for i in model["selection"]["inventoryInputs"]) == [
        "current",
        "stale",
    ]
    assert Repository(str(supplier.path)).head() == before[1]
    assert (destination.head(), supplier.head()) == before

    (tmp_path / "cache").rename(tmp_path / "old-cache")
    result = consumer.build()
    assert "inventory_unavailable" in result.codes
    model = json.loads((consumer.build("tracey").out / "index.tracey.json").read_text())
    assert not model["selection"]["complete"]
    assert sorted(i["status"] for i in model["selection"]["inventoryInputs"]) == [
        "current",
        "unavailable",
    ]
    assert (destination.head(), supplier.head()) == before


def test_selected_storage_branch_and_immutable_inventory_pins(make_site, git, tmp_path):
    """TST-54: publish on an orphan branch, retain contents and read pinned commits."""
    hub = Hub(tmp_path / "hub.git", git)
    project = Project(make_site, git, hub, "P", "# T\n\n^P-001 Original.\n")
    # Bootstrap an independent storage commit containing unrelated content.
    repo = Repository(str(hub.path))
    repo.initialize()
    initial = repo.commit(None, "README.md", b"Keep me\n", "Bootstrap inventory")
    git(repo.path, "push", str(hub.path), f"{initial}:refs/heads/inventory")
    url = hub.path.as_uri()
    project.site.conf(
        f'project = "P"\ntracey_inventory = {url + "@inventory"!r}\n'
        'html_baseurl = "https://docs.example.org/P/"\n'
    )
    default = project.commit()
    git(project.root, "push", str(hub.path), "main")
    assert project.build(strict=True).statuscode == 0
    assert git(project.root, "rev-parse", "HEAD") == default
    assert git(project.root, "status", "--porcelain") == ""
    published = git(hub.path, "rev-parse", "inventory")
    assert published != initial
    assert git(hub.path, "rev-parse", "main") == default
    assert git(hub.path, "show", "inventory:README.md") == "Keep me"
    assert git(hub.path, "show", f"inventory:{tif_path('P', 'main')}")
    git(
        hub.path,
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.invalid",
        "tag",
        "-a",
        "baseline",
        "-m",
        "Pinned",
        published,
    )
    project.branch("feature/example")
    feature = project.commit("# T\n\n^P-002 Revised.\n")
    git(project.root, "push", str(hub.path), "feature/example")
    project.build(strict=True)
    assert git(hub.path, "rev-parse", "feature/example") == feature
    assert git(project.root, "rev-parse", "HEAD") == feature
    assert git(project.root, "status", "--porcelain") == ""
    updated = git(hub.path, "rev-parse", "inventory")
    assert updated != published
    assert git(hub.path, "show", f"inventory:{tif_path('P', 'feature/example')}")
    assert git(hub.path, "show", f"inventory:{tif_path('P', 'main')}")
    # Separate branch of the same repository must not reuse the inventory cache.
    git(hub.path, "branch", "other", initial)
    assert Repository(url + "@inventory").path != Repository(url + "@other").path
    assert Repository(url + "@other").fetch() == initial

    consumer = Project(make_site, git, hub, "C", "# T\n\n^C-001 See P-001.\n")
    for selector in ("refs/tags/baseline", published):
        consumer.site.conf(
            f'project = "C"\ntracey_inventory = {[url + "@" + selector]!r}\n'
        )
        result = consumer.build(strict=True)
        assert "#P-001" in result.body()
        model = json.loads(
            (consumer.build("tracey").out / "index.tracey.json").read_text()
        )
        record = model["selection"]["inventoryInputs"][0]
        assert record["ref"] == selector
        assert record["revisionId"] == published and not record["publish"]
    consumer.site.conf(f'project = "C"\ntracey_inventory = {url + "@missing"!r}\n')
    assert "inventory_unavailable" in consumer.build().codes
    assert git(hub.path, "rev-parse", "inventory") == updated
    assert git(hub.path, "rev-parse", "main") == default
    assert "refs/heads/missing" not in git(hub.path, "for-each-ref")
    # A formerly reachable storage branch is stale, never an empty inventory.
    consumer.site.conf(f'project = "C"\ntracey_inventory = {[url + "@inventory"]!r}\n')
    consumer.build(strict=True)
    git(hub.path, "branch", "-D", "inventory")
    assert "inventory_stale" in consumer.build().codes
    model = json.loads((consumer.build("tracey").out / "index.tracey.json").read_text())
    assert model["selection"]["inventoryInputs"][0]["revisionId"] == updated
    assert not model["selection"]["complete"]


def test_selected_storage_branch_cannot_be_recreated_after_fetch(git, tmp_path):
    """TST-54: branch deletion between fetch and push cannot recreate it."""
    from sphinx_tracey.git import GitError

    hub = Hub(tmp_path / "hub.git", git)
    bootstrap = Repository(str(hub.path))
    bootstrap.initialize()
    old = bootstrap.commit(None, "README.md", b"Original", "Initialize")
    git(bootstrap.path, "push", str(hub.path), f"{old}:refs/heads/inventory")
    git(bootstrap.path, "push", str(hub.path), f"{old}:refs/heads/main")
    selected = Repository(hub.path.as_uri() + "@inventory")
    assert selected.fetch() == old
    new = selected.commit(old, "README.md", b"Updated", "Update")
    unrelated = selected.commit(None, "README.md", b"Unsafe", "Unrelated")
    with pytest.raises(GitError):
        selected.push(unrelated)
    assert git(hub.path, "rev-parse", "inventory") == old
    git(hub.path, "branch", "-D", "inventory")
    with pytest.raises(GitError):
        selected.push(new)
    assert "refs/heads/inventory" not in git(hub.path, "for-each-ref")
    assert hub.head() == old


def test_rendered_index_and_direct_federation(project, hub):
    """TST-56 (REQ-069, REQ-070): output parity and mixed inventory inputs."""
    from sphinx_tracey.tif import load

    producer = project("producer", "# Root ^SYS-001\n")
    output = producer.build(strict=True).out
    index = output / "index.tracey.json"
    assert load(index) == hub.snapshot("producer")
    consumer = project("consumer", "# Root ^REQ-001\n\nReferences SYS-001.\n")
    consumer.site.conf(f'project = "consumer"\ntracey_inventory = [{str(index)!r}]\n')
    consumer.commit()
    result = consumer.build(strict=True)
    assert result.warnings == ""
    assert "https://docs.example.org/producer/index.html#SYS-001" in result.body()
    model = load(consumer.build("tracey").out / "index.tracey.json")
    assert model["selection"]["complete"]
    assert model["selection"]["inventoryInputs"][0]["contentSha256"]
    assert model["selection"]["externalProjects"][0]["id"] == "producer"

    # Equivalent read inputs deduplicate facts; retain both independent witnesses.
    consumer.site.conf(
        f'project = "consumer"\ntracey_inventory = [{str(index)!r}, {str(hub.path)!r}]\n'
    )
    consumer.commit()
    combined = load(consumer.build("tracey", strict=True).out / "index.tracey.json")
    assert combined["selection"]["complete"]
    assert len(combined["selection"]["inventoryInputs"]) == 2
    assert len(combined["selection"]["externalProjects"]) == 1
    assert len(combined["selection"]["externalProjects"][0]["inventoryInputs"]) == 2


def test_html_and_latex_preview_index(site):
    """TST-56 (REQ-069): fixed output names and reference-only previews."""
    from sphinx_tracey.tif import load

    site.index("# Root ^REQ-001\n")
    for builder in ("html", "dirhtml", "latex"):
        result = site.build(builder, strict=True)
        index = load(result.out / "index.tracey.json")
        assert index["purpose"] == "export"
        assert index["contentProfile"] == "reference-only"
        assert index["items"][0]["identity"]["id"] == "REQ-001"


def test_http_index_relative_destinations_and_stale_cache(project, monkeypatch):
    """TST-56 (REQ-070): HTTP retrieval, invalid replacement and cache freshness."""
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    from sphinx_tracey.tif import load

    producer = project("producer", "# Root ^SYS-001\n")
    producer.site.conf('project = "producer"\n')
    producer.commit()
    output = producer.build(strict=True).out
    index = output / "index.tracey.json"
    assert load(index)["destinations"][0]["uri"] == "index.html#SYS-001"
    handler = partial(SimpleHTTPRequestHandler, directory=output)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}/"
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    consumer = project("consumer", "# Root ^REQ-001\n\nReferences SYS-001.\n")
    consumer.site.conf(f'project = "consumer"\ntracey_inventory = [{base!r}]\n')
    consumer.commit()
    try:
        result = consumer.build(strict=True)
        assert not result.warnings
        assert base + "index.html#SYS-001" in result.body()
        original = index.read_bytes()
        index.write_text('{"corrupt": true}', encoding="utf-8")
        invalid = load(consumer.build("tracey").out / "index.tracey.json")
        assert not invalid["selection"]["complete"]
        assert invalid["selection"]["inventoryInputs"][0]["status"] == "unavailable"
        assert not invalid["selection"]["externalProjects"]
        index.write_bytes(original)
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
    stale = load(consumer.build("tracey").out / "index.tracey.json")
    assert stale["selection"]["inventoryInputs"][0]["status"] == "stale"
    assert not stale["selection"]["complete"]
    assert stale["selection"]["externalProjects"][0]["id"] == "producer"


def test_dirty_rendered_index_cannot_be_consumed(project, hub):
    """TST-56 (REQ-069, REQ-070): dirty preview is not an authoritative inventory."""
    from sphinx_tracey.tif import load

    producer = project("producer", "# Root ^SYS-001\n")
    index = producer.build(strict=True).out / "index.tracey.json"
    assert load(index)["purpose"] == "inventory"
    producer.site.index("# Changed ^SYS-002\n")
    producer.build()
    assert load(index)["purpose"] == "export"
    assert hub.ids("producer") == ["SYS-001"]
    consumer = project("consumer", "# Root ^REQ-001\n")
    consumer.site.conf(f'project = "consumer"\ntracey_inventory = [{str(index)!r}]\n')
    consumer.commit()
    model = load(consumer.build("tracey").out / "index.tracey.json")
    assert not model["selection"]["complete"]
    assert model["selection"]["inventoryInputs"][0]["status"] == "unavailable"


def test_filesystem_index_without_public_base_is_semantic_only(project):
    """TST-56 (REQ-070): no invented public destination for a filesystem index."""
    from sphinx_tracey.tif import load

    producer = project("producer", "# Root ^SYS-001\n")
    producer.site.conf('project = "producer"\n')
    producer.commit()
    output = producer.build(strict=True).out
    consumer = project("consumer", "# Root ^REQ-001\n\nReferences SYS-001.\n")
    consumer.site.conf(
        f'project = "consumer"\ntracey_inventory = [{str(output) + "/"!r}]\n'
    )
    consumer.commit()
    model = load(consumer.build("tracey").out / "index.tracey.json")
    assert any(item["identity"]["id"] == "SYS-001" for item in model["items"])
    assert not any(d["item"]["id"] == "SYS-001" for d in model["destinations"])
