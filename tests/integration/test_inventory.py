"""Distributed traceability with disposable Git repositories (EXP-06)."""

from __future__ import annotations

import json
import shutil
import threading

import pytest

from sphinx_tracey.git import normalize_url, redact
from sphinx_tracey.inventory import (
    Repository,
    Snapshot,
    SnapshotError,
    Synchronizer,
    encode,
    snapshot_path,
)


class Project:
    """A documentation project in its own Git repository."""

    def __init__(self, make_site, git, hub, name, text):
        self.git, self.hub, self.name = git, hub, name
        self.site = make_site(name)
        self.site.conf(
            f'project = "{name}"\ntracey_inventory_url = {str(hub.path)!r}\n'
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
            self.git(self.path, "show", f"main:{snapshot_path(project, branch)}")
        )

    def ids(self, project, branch="main"):
        return [a["id"] for a in self.snapshot(project, branch)["artifacts"]]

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
    assert result.warnings == "" and "published 2 artifacts" in result.status
    assert hub.files() == ["projects/sys%2Etem/main/snapshot.json"]
    snapshot = hub.snapshot("sys.tem")
    assert snapshot["commit"] == producer.git(producer.root, "rev-parse", "HEAD")
    assert snapshot["default_branch"] == snapshot["branch"] == "main"
    assert snapshot["artifacts"] == [
        {
            "id": "SYS-001",
            "kind": "section",
            "title": "Login",
            "uri": "https://docs.example.org/sys.tem/index.html#SYS-001",
        },
        {
            "id": "SYS-002",
            "kind": "paragraph",
            "title": "",
            "uri": "https://docs.example.org/sys.tem/index.html#SYS-002",
        },
    ]

    consumer = project(
        "Software",
        "# T\n\n^SW-001 satisfies SYS-001\n\nLater SYS-009\n"
        "\n```{trace-list}\n:external:\n```\n",
    )
    result = consumer.build()
    assert result.codes == ["5:undefined_reference"]
    assert (
        'href="https://docs.example.org/sys.tem/index.html#SYS-001" title="Login (sys.tem)"'
        in result.body()
    )
    model = consumer.build("tracey")
    assert ("SW-001", "satisfies", "SYS-001") in model.edges
    # An unresolved reference to a third project must not block its publication.
    assert hub.ids("Software") == ["SW-001"]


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
    assert "projects/P/feature%2Fa%2Eb/snapshot.json" in hub.files()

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
    assert hub.files() == ["projects/P/main/snapshot.json"]


def test_missing_destination(project, hub):
    """TST-23 (REQ-035)."""
    producer = project("P", "# T\n\n^P-1 x\n")
    producer.site.conf(f'project = "P"\ntracey_inventory_url = {str(hub.path)!r}\n')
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
    path = snapshot_path("P", "main")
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
    assert hub.files() == ([snapshot_path("P", branch)] if publishes else [])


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
        ('tracey_inventory_url = "--upload-pack=x"', "invalid_configuration"),
        ('tracey_inventory_url = "https://127.0.0.1:1/x.git"', "inventory_unavailable"),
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
