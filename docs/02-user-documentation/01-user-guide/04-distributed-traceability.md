# Working across projects

(distributed-traceability)=

## Distributed traceability

Use a dedicated Git repository as the shared inventory when requirements, design and test documentation live in separate projects. Each project retains authority over its own definitions. The inventory stores reference-only TIF snapshots with definitions and direct relationship evidence; legacy snapshots remain readable.

### Set up two projects

Use disposable repositories for this tutorial. Create an empty bare inventory with Git (or use a dedicated hosted Git repository):

~~~bash
git init --bare -b main inventory.git
~~~

Create two independent Sphinx source repositories, each with a configured `origin` and a known default branch (`git remote set-head origin main` if appropriate). Start both on the branch `main`. Use a unique standard Sphinx project name in each. Configure the absolute path to the same disposable inventory in each `conf.py` (replace the example path with your local path; use a Git URL for a hosted inventory):

~~~python
extensions = ["sphinx_tracey"]
project = "System"
tracey_inventory = "/absolute/path/to/inventory.git"
html_baseurl = "https://docs.example.org/system/"
~~~

In the System project's `index.md`:

~~~markdown
# System requirements

## Operator authentication ^SYS-001

Only authenticated operators may initiate measurements.
~~~

Commit the source and configuration, then run `sphinx-build -b html -W . _build/html`. The eligible HTML build publishes the System snapshot automatically. Set `html_baseurl` to the real deployed documentation URL before publishing a real project; the example domain is illustrative, and building does not deploy HTML.

In the Software project's `conf.py` use the same inventory URL, set `project = "Software"` and its own `html_baseurl`. In its `index.md`:

~~~markdown
# Software requirements

## Credential check ^SW-001

Satisfies SYS-001.

```{tracey-index}
:family: SYS, SW
:columns: id,title,outgoing
:external:
```
~~~

Commit the Software sources and build HTML in the same way. The System identifier resolves from the inventory and links to the System documentation's published destination. The Software snapshot includes its own local items. For a project that should only consume snapshots, use a list containing the inventory locator instead of the scalar. Tracey never attempts publication to a consumption-only inventory.

### Synchronization and publication

The `tracey_inventory` setting controls read inputs and publication authority. A string consumes and publishes to one repository. A list consumes without publishing, even if it contains just one locator. A mapping separates the publication destination from additional consumption-only repositories:

~~~python
tracey_inventory = {
    "publish": "https://git.example/product-inventory.git",
    "consume": [
        "https://git.example/handbook-inventory.git",
        "https://git.example/supplier-inventory.git",
    ],
}
~~~

The publication repository is also consumed. Never configure a downstream consumer as an input just to publish upstream documentation; reverse relationships are available in the context that consumes both sides. Omit the setting for local-only builds. Replace the obsolete `tracey_inventory_url` key, rather than specifying both. See the [configuration design](../../03-specification/03-software-design/04-detailed-design.md#planned-inventory-federation-wp-20).

A configured inventory URL identifies a Git repository. The extension discovers the current project's branch and selects one snapshot per external project: matching branch if present, otherwise the external project's default branch. Missing items do not fall back within another snapshot. A committed, successfully validated source revision can publish its snapshot; uncommitted changes remain local. The effective inventory requires globally unambiguous exact IDs. Offline builds may use cache with a warning or proceed with local data. No force-push or implicit renumbering occurs.

The current publisher runs after successful `html` and `dirhtml` builds, with a known source branch and default branch of `origin`. It refuses publication for errors, pending definitions, relevant uncommitted sources or warnings in a strict build. The `tracey` builder and allocation command do not publish snapshots. Git read/write permissions and ordinary Git authentication apply; use a credential helper or SSH credentials, not secrets embedded in configuration.

The shared inventory publishes `.tracey/snapshots/<project>/<branch>/index.tracey.json` using the reference-only TIF contract. Other repository content is allowed and preserved; only the namespaced snapshot paths are discovered. Existing pre-release inventories under `projects/` must be explicitly relocated or republished; Tracey does not read or delete that old location. It requires a portable source repository URL and byte-identical committed sources (disable Git checkout text conversion or set appropriate attributes if necessary). Upgrade readers before migrating publishers: the new reader recognizes legacy `snapshot.json`, but a present TIF snapshot takes precedence even if invalid. Automatic publication excludes scoped text, titles, evidence phrases, diagnostics messages and imported facts. Give the inventory the same access classification as the shared metadata: project, branch, revision, identifiers, scope kinds and documentation URLs may be visible to inventory readers. Use a disposable inventory when experimenting.

Authoritative external relationships appear in incoming and outgoing views without duplicating an authored assertion. A stale historical target version or missing external endpoint makes the effective model incomplete; a legacy snapshot supplies identities and links but not distributed edge evidence. Offline use may warn about stale or missing snapshots; do not treat a partial model as proof of coverage. A duplicate exact ID across contributing projects is ambiguous. Use globally distinct families or identifiers, or resolve collisions with the responsible authors. The [reference](../04-reference/02-configuration-and-cli.md#configuration) describes settings and the [continuation](../../05-development-and-maintenance/08-evidence-ledger/index.md) records remaining localization changes.

(selecting-an-inventory-storage-reference)=

### Selecting an inventory storage reference

The storage reference syntax (ADR-024) is implemented and independently verified in WP-20. Use a URL ending in `@inventory` to select an existing orphan branch in a documentation repository. Without a suffix, Tracey selects the default branch. An explicit `refs/heads/inventory` is equivalent to the bare branch suffix.

~~~python
tracey_inventory = {
    "publish": "https://github.com/hermesbaby/sphinx-tracey.git@inventory",
    "consume": [
        "git+https://github.com/hermesbaby/engineering-handbook.git@inventory",
    ],
}
~~~

For read-only analysis, select a tag with `@refs/tags/v1.0` or a full commit hash. Tags may move; use a full commit hash for an immutable baseline. Place such locators only in a consumption list, not in a scalar read/write value or publication field. Initialize an orphan storage branch explicitly before configuring it; a missing ref is unavailable, not a request to create it. Ordinary Git URL prefixes remain supported, as do the equivalent VCS-prefixed forms. The inventory stores source branch snapshots in its usual directories; other files in the selected storage branch are preserved.
