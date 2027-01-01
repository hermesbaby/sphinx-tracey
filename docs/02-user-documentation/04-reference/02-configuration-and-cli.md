# Configuration and command line

(configuration)=

## Configuration

Tracey requires no additional configuration for local authoring. Add `"sphinx_tracey"` to `extensions`; MyST is activated automatically. If also listing `"myst_parser"`, list it first.

| Setting                | Default    | Purpose                                                            |
| :--------------------- | :--------- | :----------------------------------------------------------------- |
| `tracey_inventory`     | `""`       | Optional Git inventory string, list or mapping.                    |
| `tracey_vocabulary`    | `{}`       | Select packaged, file and inline YAML relationship vocabulary.     |
| `tracey_relationships` | `{}`       | Extend typed relationship vocabulary.                              |
| `tracey_conjunctions`  | `[]`       | Additive conjunctions in target lists.                             |
| `tracey_constraints`   | `[]`       | Relationship-count checks.                                         |
| `tracey_id_format`     | `"[{id}]"` | Visible spelling of definition identifiers.                        |
| `tracey_tif_content`   | `False`    | Explicitly include scoped text in the local TIF export.            |
| `tracey_tif_documents` | `""`       | Comma-separated Sphinx document names for an incomplete selection. |

The inventory setting accepts the forms in the [federation interface](../../03-specification/03-software-design/04-detailed-design.md#planned-inventory-federation-wp-20) (REQ-068, TST-54). The string shorthand retains single-inventory read/write semantics; the list shorthand is read-only, and a mapping explicitly selects optional `publish` and `consume` inputs. Empty string, list or mapping disables inventory access. The storage-ref suffix syntax (ADR-024) is described in the [storage reference guide](../01-user-guide/04-distributed-traceability.md#selecting-an-inventory-storage-reference). Snapshots occupy `.tracey/snapshots/<encoded-project>/<encoded-source-branch>/index.tracey.json` (ADR-025); unrelated files are not inventory inputs. Relative paths resolve from the configuration directory; invalid configuration, including the obsolete `tracey_inventory_url` key, prevents all inventory access.

The format controls definition presentation only; use the `{id}` placeholder. It does not change exact identity or reference syntax.

~~~python
tracey_id_format = "({id})"
~~~

A definition authored as `^REQ-001` displays as `(REQ-001)` instead of `[REQ-001]`. The bare reference `REQ-001` still resolves to the same item.

See [domain-specific vocabulary examples](../03-engineering-practices/02-domain-vocabularies.md) for optional composable engineering resources.

The optional `tracey_vocabulary` dictionary accepts `builtin` (Boolean, default true), `files` (list of YAML paths relative to the configuration directory, default empty) and `inline` (YAML string, default empty). These options can be combined. Disabling the built-in relationship vocabulary does not disable generic references or additive conjunctions.

~~~python
tracey_vocabulary = {
    "builtin": False,
    "files": ["custom.yaml"],
    "inline": "relationships: enables",
}
~~~

A vocabulary file contains a `relationships` root property, with optional `schemaVersion: "1.0"`. Use the [version 1 vocabulary schema](https://raw.githubusercontent.com/hermesbaby/sphinx-tracey/main/src/sphinx_tracey/schemas/vocabulary-1.schema.json) in a YAML-capable editor. The schema is also shipped in the package. Tracey accepts scalar or list shorthand and full mappings with optional `forward`, `inverse`, `neutral` and `families` keys. Directional aliases can use scalar, list or language-code mappings; family restrictions use `source` and `target` selections of [family selectors](04-generated-views.md#family-selectors), for example `{source: STK:*, target: NEED}`. The canonical key is the default forward alias if no forward value is supplied. Conflicting aliases or differing explicit family restrictions are rejected, not overridden by file order. Vocabulary files are configuration resources, not Markdown frontmatter or sources of relationship edges.

The existing `tracey_relationships` Python dictionary remains supported as an additive compatibility interface; its family pairs retain the `(source, target)` tuple syntax. The same semantic conflict checks apply. `tracey_conjunctions` adds phrases without replacing the built-in conjunctions.

`tracey_constraints` is a list of dictionaries. Each includes `family`, a [family selector](04-generated-views.md#family-selectors); options are `direction` (default `incoming`), `type` (default `references`), `min` (default 1), `max` (default no upper bound), and `severity` (default `warning`, alternatively `error`). Each counts unique direct relationships for the selected locally defined items. If the family has no local item, the constraint checks nothing and `tracey.empty_constraint` reports it. Use strict Sphinx builds to fail on warnings as well. This does not execute tests or prove compliance.

Relevant native Sphinx settings:

| Setting                  | Purpose                                                            |
| :----------------------- | :----------------------------------------------------------------- |
| `project`                | Unique project name for the shared inventory.                      |
| `html_baseurl`           | Absolute HTTP(S) base URL for published external destinations.     |
| `language`               | Output language, independent of authoring vocabulary.              |
| `tracey_source_language` | Optional authored language override for custom language selection. |
| `myst_enable_extensions` | Enable syntax such as `deflist`, `colon_fence` and `dollarmath`.   |
| `extensions`             | Enable native third-party directives such as `sphinx_design`.      |

See [distributed traceability](../01-user-guide/04-distributed-traceability.md#distributed-traceability) before configuring inventory synchronization; eligible builds can publish Git snapshots.

## Command-line interface

| Command or option                         | Effect                                                 |
| :---------------------------------------- | :----------------------------------------------------- |
| `sphinx-tracey --help`                    | Show commands and help.                                |
| `sphinx-tracey --version`                 | Show the installed version.                            |
| `sphinx-tracey allocate --help`           | Show allocation arguments and options.                 |
| `sphinx-tracey allocate docs`             | Allocate pending zero-suffix IDs in eligible sources.  |
| `-n`, `--dry-run`                         | Validate and show assignments without writing.         |
| `-c PATH`                                 | Directory of `conf.py` (defaults to source directory). |
| `-d PATH`                                 | Separate persistent allocator doctree cache.           |
| `-D NAME=VALUE`                           | Override a configuration setting; repeat as needed.    |
| `sphinx-build -b tracey -W docs _build/t` | Export diagnostic model; no source writes.             |
| `sphinx-build -b html -W docs _build/h`   | Render HTML; may publish an enabled Git inventory.     |

The `allocate` positional path is the Sphinx source directory, not an individual Markdown file. Its configuration determines the effective corpus. Do not share its `-d` cache with `sphinx-build`. Allocation returns 0 for successful dry runs, writes and no-op runs; allocation conflicts/exhaustion return 1, and incorrect arguments or Sphinx setup errors return 2. Inventory diagnostics may be warnings. Read the actual command output; these exit codes do not represent test execution or a standalone coverage gate.

~~~bash
sphinx-tracey allocate docs --dry-run
sphinx-tracey allocate docs
sphinx-build -b html -W docs _build/html
~~~

Save all editor buffers first. Review the dry-run assignments, execute allocation, then inspect `git diff` and reload changed files in the editor. For a live-save workflow, run the explicit allocation command before rebuilding on saved changes, with a separate cache if desired. Ensure the watcher converges after its own edits (the allocator is idempotent). It is not an implicit Sphinx build action. Do not run allocation against this specification binder.

If the inventory is enabled, even a dry run can read Git/cache state but the allocator never publishes snapshots. Unsafe, conflicting or stale observations prevent allocation; fix the diagnostics before retrying. The independent analysis commands are described below.
