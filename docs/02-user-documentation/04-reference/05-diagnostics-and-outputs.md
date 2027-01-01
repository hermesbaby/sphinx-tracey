# Diagnostics and machine-readable outputs

## Diagnostics and troubleshooting

Tracey uses stable diagnostic codes, normally displayed by Sphinx as `[tracey.code]`. Use the source location and related locations, correct source rather than suppressing findings, and rebuild. Strict builds (`-W`) fail on warnings too. Errors indicate invalid or unsafe semantics; the diagnostic export may still contain the unaffected portions. A valid local model is not a guarantee of complete external evidence.

| Code                        | Default severity | What to check                                                                 |
| :-------------------------- | :--------------: | :---------------------------------------------------------------------------- |
| `malformed_definition`      | Warning          | Grammar, separators, initial letter and suffix width.                         |
| `misplaced_anchor`          | Warning          | Put marker at an eligible logical boundary.                                   |
| `stray_identifier`          | Warning          | Detached markers attach only to supported preceding structured blocks.        |
| `multiple_definitions`      | Error            | Keep one definition per native scope.                                         |
| `ambiguous_scope`           | Error            | Separate competing or overlapping structural scopes.                          |
| `duplicate_id`              | Error            | Define the exact ID once in the effective inventory.                          |
| `duplicate_number`          | Error            | Avoid reusing a numerical slot with a different spelling.                     |
| `anchor_collision`          | Error            | Check competing native Sphinx destinations.                                   |
| `undefined_reference`       | Warning          | Check exact spelling, case, selected branch and inventory.                    |
| `potential_typo`            | Warning          | Confirm the intended ID; suggestions never resolve automatically.             |
| `similar_definition`        | Warning          | Check whether closely similar IDs are deliberate.                             |
| `similar_family`            | Warning          | Check whether closely similar families are deliberate.                        |
| `pending_allocation`        | Warning          | Save and run explicit allocation; pending IDs are not targets.                |
| `allocation_exhausted`      | Error            | The 18-digit slot limit was reached; whole batch rejected.                    |
| `allocation_conflict`       | Error            | Fix contradictory/stale observations or competing writes; try again.          |
| `allocation_write_failed`   | Error            | Check permissions and reported completed paths; inspect diff.                 |
| `relationship_conflict`     | Error            | Check header, written predicate and allowed endpoint family pair.             |
| `missing_subject`           | Error            | Identify enclosing scope or write an explicit subject.                        |
| `ambiguous_predicate`       | Error            | Write active/passive predicate or a unique family orientation.                |
| `invalid_relationship_cell` | Error            | Use a full declaration, additive bare target list or empty cell.              |
| `unsupported_context`       | Error            | Choose a supported native context; check bounded source profiles.             |
| `repeated_definition`       | Error            | Do not instantiate the same identified include more than once.                |
| `inventory_unavailable`     | Warning          | Check Git reachability, cache and selected default branch.                    |
| `inventory_stale`           | Warning          | Restore access before making completeness claims.                             |
| `inventory_authentication`  | Warning          | Check credentials and Git read/write permissions.                             |
| `translation_identifier`    | Warning          | Correct missing, changed or introduced identifiers in the translated message. |
| `missing_destination`       | Warning          | Publish valid HTML with the correct HTTP(S) `html_baseurl`.                   |
| `inventory_conflict`        | Error            | Resolve project identity or effective-snapshot conflicts.                     |
| `invalid_configuration`     | Error            | Check type, values, vocabulary and configuration format.                      |
| `report_coverage`           | Warning          | Correct the criterion or supply complete evidence for the selected paths.     |
| `constraint_violation`      | Warning          | Check unique direct links against the configured min/max and type.            |
| `empty_constraint`          | Warning          | Correct the family selector; the constraint applies to no local item.         |

Constraint severity can be configured as `error`. Allocation can report errors directly on the command line; correct the source and retry rather than bypassing safety checks. If an external ID resolves but cannot link, inspect its published destination. A generic edge instead of the expected typed edge usually means a declaration is not a complete supported sentence/cell (or it is in a protected context). A caret not disappearing can indicate a literal/escaped context, an invalid placement or a parser configuration conflict. Do not edit generated output as a remedy.

## Machine-readable outputs

The `tracey` Sphinx builder writes `tracey.json` in its output directory. In the current schema, inspect the `items`, `pending`, `occurrences`, `relationships`, `diagnostics` and source-provenance information. The root property `schema_version` is 2. Since this version, `family` contains the segments of a named family without the name, for example `["STK"]` for `STK:Author`; `number` distinguishes it from a numbered family, because it is `null`. A definition marker range is distinct from the ordered scope fragments and occurrence source range. Native graph labels and generated data use their own locator/provenance information; partial or unavailable locations are explicit. The legacy Git inventory remains readable with missing provenance and edge evidence. New publication uses reference-only TIF, including the locally authored item identities, source revision, destinations and direct edge evidence, without body text, titles or imported facts.

The `tracey` builder writes the canonical versioned interchange file `index.tracey.json`, alongside its separate diagnostic export. Ordinary HTML, dirhtml and LaTeX builds also write that canonical index. Its independent reader is available as `sphinx_tracey.tif.load(path)` (a pathlib path), which validates the schema and semantic invariants without fetching anything. Use `verify_source_bytes(model, root)` to check a local checkout against witnessed byte identities. The default export is reference-only and complete for the effective local project; enabling content or selecting documents is explicit. Document selection produces an incomplete model with required endpoint descriptors, not proof of complete coverage. Inventory publication uses TIF; the legacy reader remains for migration. The standalone CLI accepts this versioned export. See the [TIF specification](../../03-specification/05-interface-specifications/01-tracey-interchange-format.md) and the [user guide](../01-user-guide/index.md) for exact commands and limitations.
