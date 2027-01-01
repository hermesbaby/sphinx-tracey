# Generated traceability views

## Generated views

All Tracey directives use the `tracey-` prefix. All current views are derived from the effective semantic model. They do not create evidence or modify sources. Output is available in supported builders; generated links are navigable where the builder supports internal and external destinations. Arguments are local to each invocation.

### Item index

~~~markdown
```{tracey-index}
:id: REQ-055, REQ-056
:columns: id,scope,incoming
:type: verifies
```
~~~

The following live invocation uses two actual requirements in this binder; it shows their incoming verification relationships, not test results.

~~~{tracey-index}
:id: REQ-055, REQ-056
:columns: id,scope,incoming
:type: verifies
~~~

`:columns:` defaults to `id,title,document`. Accepted values are `id`, `title`, `document`, `family`, `scope`, `incoming`, `outgoing`, `provenance`. The `provenance` column exposes graphical occurrence locations; for precise native textual ranges inspect the diagnostic export. `:type:` restricts incoming/outgoing relationship display, not which items appear.

### Item list

~~~markdown
```{tracey-list}
:id: TST-43, TST-44
```
~~~

~~~{tracey-list}
:id: TST-43, TST-44
~~~

This compact list links to the selected test scenarios and displays their titles. It shares item-selection options with the index but does not accept `:columns:` or `:type:`.

### Traceability matrix

~~~markdown
```{tracey-matrix}
:rows: REQ
:columns: GUIDE
:id: REQ-055, REQ-056
:direction: incoming
```
~~~

~~~{tracey-matrix}
:rows: REQ
:columns: GUIDE
:id: REQ-055, REQ-056
:direction: incoming
~~~

In this live view the rows are two provenance requirements and the column is the guide's physical provenance example. An incoming mark denotes a direct relationship from the column item to a row item (generic by default if present alongside other types). A mark and totals count intersections, not occurrences or test outcomes. Both `:rows:` and `:columns:` are required and accept comma-separated family selectors. Matrix filters act on rows; column selection uses column families and external visibility. `:direction:` defaults to `outgoing`; `:type:` restricts the included canonical keys (when absent, all types are considered).

### Next-ID view

~~~markdown
```{tracey-next-id}
:family: GUIDE
```
~~~

~~~{tracey-next-id}
:family: GUIDE
~~~

Shows the next available ID, last completed ID and item count for each selected numbered family. If the family is exhausted, it displays Exhausted. The optional `:family:` filter limits the families; when omitted, all discovered numbered families with completed members are shown. It is not an allocation operation.

### Selection options

These options apply to the index and list; the matrix has the same row filters except `:family:` and uses the separately required row families.

| Option             | Meaning                                                        |
| :----------------- | :------------------------------------------------------------- |
| `:family:`         | Comma-separated family selectors, such as `REQ` or `STK:*`.    |
| `:id:`             | Comma-separated case-sensitive identifier/glob patterns.       |
| `:document:`       | Sphinx document names or glob patterns, without extensions.    |
| `:scope:`          | Comma-separated scope kinds (see scope catalog).               |
| `:within:`         | Descendants of exact identified scope, excluding scope itself. |
| `:exclude-within:` | Exclude descendants of exact scope, not the scope itself.      |
| `:sort:`           | `id` (natural ID order, default) or `document` (source order). |
| `:external:`       | Presence flag to include external inventory items.             |

Filters combine conjunctively; a comma-separated filter permits any of its listed values. Empty selections render a message rather than inventing items. A matrix always represents direct links, not implicit containment, reachability or transitive satisfaction.

(family-selectors)=

### Family selectors

A family selector is either a plain name or ends with a delimiter and an asterisk. `REQ` selects the identifiers with a number, such as `REQ-001`. `STK:*` selects the identifiers with a name, such as `STK:Author`. The kind of the delimiter is irrelevant, and families with further segments are not included: neither does `REQ` select `REQ-CAMERA-001`, nor does `STK:*` select `STK:Medical:Nurse`. The same selectors apply to constraints, vocabulary pairs, reports, the command line and the explorer. In contrast, `:id: STK:*` is a pattern that matches the exact spelling.

~~~markdown
```{tracey-index}
:family: STK:*
:columns: id,family
```
~~~

The following live view shows the stakeholder roles of this binder.

~~~{tracey-index}
:family: STK:*
:columns: id,family
~~~

### Multi-hop analysis and coverage report

The independent CLI accepts a local TIF export; it never rebuilds or retrieves an inventory. Run `sphinx-tracey --help` or the individual subcommand help for all arguments.

| Command                 | Purpose                                           |
| :---------------------- | :------------------------------------------------ |
| `validate MODEL`        | Validate wire structure and model validity.       |
| `query MODEL`           | Inspect direct or indirect paths and coverage.    |
| `check MODEL`           | Evaluate the required `--min-coverage` threshold. |

All three commands accept `--format text` (default) or `--format json`. Validation also accepts `--source-root ROOT` for explicit local source-byte verification. Query and check accept the following options; the corresponding `tracey-report` directive uses colon-delimited option names, with multiple values separated by commas rather than repeated flags.

| CLI option                             | Meaning                                                       |
| :------------------------------------- | :------------------------------------------------------------ |
| `--source`, `--target`                 | Select source and target by family selector; quote `'STK:*'`. |
| `--source-id`, `--target-id`           | Select exact, case-sensitive completed identifiers.           |
| `--source-project`, `--target-project` | Select endpoint projects by exact project identity.           |
| `--project`                            | Restrict all vertices, including intermediate path vertices.  |
| `--relationship`                       | Select canonical relationship keys.                           |
| `--direction`                          | `forward` (default), `backward` or `both`.                    |
| `--max-depth`                          | Maximum hops (default 1; 0 means unbounded).                  |
| `--min-coverage`                       | Exact threshold from 0 to 100 (check only).                   |

Repeated options are alternatives within one filter; different filters intersect. Omitted filters impose no restriction. Quality gates compare exact ratios before rounding; 0 denotes pass, 1 an evaluated failure and 2 invalid or indeterminate input. Query returns known observations even for incomplete valid input, labeled unknown; it does not certify coverage. Invalid arguments are reported on stderr. Empty source or target sets cannot pass a gate.

~~~markdown
```{tracey-report}
:source: REQ
:target: TST
:relationship: verifies
:direction: backward
:max-depth: 2
:uncovered:
```
~~~

The optional `:uncovered:` flag hides successful paths but retains coverage totals and uncovered sources. The optional `:min-coverage:` emits a native warning on failure or indeterminate evidence. Generated links do not add authored occurrences. See the live report in the [test specification](../../04-verification-and-assurance/02-test-specification.md).

### Interactive HTML explorer

`tracey-explorer` takes no body or mandatory arguments. Its optional `:view:` selects `table` (default), `cards`, `tree`, `relationships`, `matrix`, `findings` or `paths`. Optional comma-separated `:family:`, `:project:` and `:relationship:` set the initial filter values. All instances are independently interactive and retain one shared inert snapshot per containing HTML page. The matrix shows direct edges and clips the visible grid to 40 rows/columns with an explicit notice; coverage totals use the full selection. The adjacent path view supports the shared depth/direction semantics, and findings distinguish observed orphans, uncovered sources, pending allocation, unresolved/ambiguous occurrences and diagnostics. The explorer does not expose optional authored scope text or evaluate CI pass/fail.

The directive is rendered only by Sphinx HTML, DirHTML and SingleHTML builders. Other builders omit it completely. The [live explorer](../../03-specification/05-interface-specifications/02-traceability-explorer.md#live-explorer) demonstrates the default presentation. Use the available native links to navigate to source documentation; missing destinations are not invented.
