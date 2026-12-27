# User reference

Use this chapter to look up authoring syntax, supported scopes, commands, configuration, views, vocabulary and diagnostics. For a first project and practical workflows, start with the [user guide](01-user-guide.md). Unless explicitly identified as planned or partial, the interfaces described here are implemented in the development version; see the [continuation](06-continuation.md) for release acceptance evidence.

## Configuration

Tracey requires no additional configuration for local authoring. Add `"sphinx_tracey"` to `extensions`; MyST is activated automatically. If also listing `"myst_parser"`, list it first.

| Setting                    | Default    | Purpose                                      |
| -------------------------- | ---------- | -------------------------------------------- |
| `tracey_inventory_url`     | `""`       | Optional shared Git repository URL or path.  |
| `tracey_relationships`     | `{}`       | Extend typed relationship vocabulary.        |
| `tracey_conjunctions`      | `[]`       | Additive conjunctions in target lists.        |
| `tracey_constraints`       | `[]`       | Relationship-count checks.                   |
| `tracey_id_format`         | `"[{id}]"` | Visible spelling of definition identifiers.  |

The format controls definition presentation only; use the `{id}` placeholder. It does not change exact identity or reference syntax.

~~~python
tracey_id_format = "({id})"
~~~

A definition authored as `^REQ-001` displays as `(REQ-001)` instead of `[REQ-001]`. The bare reference `REQ-001` still resolves to the same artifact.

`tracey_relationships` maps canonical types to dictionaries of `forward`, `inverse`, `neutral` phrases and optional `families` (allowed source/target pairs). Built-in aliases remain enabled; conflicting phrases are rejected. `tracey_conjunctions` adds phrases without replacing the built-in conjunctions. See the relationship examples in the guide.

`tracey_constraints` is a list of dictionaries. Each includes `family`; options are `direction` (default `incoming`), `type` (default `references`), `min` (default 1), `max` (default no upper bound), and `severity` (default `warning`, alternatively `error`). Each counts unique direct relationships for the selected locally defined artifacts. Use strict Sphinx builds to fail on warnings as well. This does not execute tests or prove compliance.

Relevant native Sphinx settings:

| Setting                  | Purpose                                                            |
| ------------------------ | ------------------------------------------------------------------ |
| `project`                | Unique project name for the shared inventory.                       |
| `html_baseurl`           | Absolute HTTP(S) base URL for published external destinations.       |
| `language`               | Output language, independent of authoring vocabulary.               |
| `myst_enable_extensions` | Enable syntax such as `deflist`, `colon_fence` and `dollarmath`.     |
| `extensions`             | Enable native third-party directives such as `sphinx_design`.       |

See [distributed traceability](01-user-guide.md#distributed-traceability) before configuring inventory synchronization; eligible builds can publish Git snapshots.

## Command-line interface

| Command or option                        | Effect                                                |
| ---------------------------------------- | ----------------------------------------------------- |
| `sphinx-tracey --help`                   | Show commands and help.                               |
| `sphinx-tracey --version`                | Show the installed version.                           |
| `sphinx-tracey allocate --help`          | Show allocation arguments and options.                 |
| `sphinx-tracey allocate docs`            | Allocate pending zero-suffix IDs in eligible sources.   |
| `-n`, `--dry-run`                        | Validate and show assignments without writing.          |
| `-c PATH`                                | Directory of `conf.py` (defaults to source directory). |
| `-d PATH`                                | Separate persistent allocator doctree cache.           |
| `-D NAME=VALUE`                          | Override a configuration setting; repeat as needed.    |
| `sphinx-build -b tracey -W docs _build/t` | Export diagnostic model; no source writes.             |
| `sphinx-build -b html -W docs _build/h`   | Render HTML; may publish an enabled Git inventory.      |

The `allocate` positional path is the Sphinx source directory, not an individual Markdown file. Its configuration determines the effective corpus. Do not share its `-d` cache with `sphinx-build`. Allocation returns 0 for successful dry runs, writes and no-op runs; allocation conflicts/exhaustion return 1, and incorrect arguments or Sphinx setup errors return 2. Inventory diagnostics may be warnings. Read the actual command output; these exit codes do not represent test execution or a standalone coverage gate.

~~~bash
sphinx-tracey allocate docs --dry-run
sphinx-tracey allocate docs
sphinx-build -b html -W docs _build/html
~~~

Save all editor buffers first. Review the dry-run assignments, execute allocation, then inspect `git diff` and reload changed files in the editor. For a live-save workflow, run the explicit allocation command before rebuilding on saved changes, with a separate cache if desired. Ensure the watcher converges after its own edits (the allocator is idempotent). It is not an implicit Sphinx build action. Do not run allocation against this specification binder.

If the inventory is enabled, even a dry run can read Git/cache state but the allocator never publishes snapshots. Unsafe, conflicting or stale observations prevent allocation; fix the diagnostics before retrying. Detailed standalone queries, TIF validation and CLI quality gates are planned, not current commands.
