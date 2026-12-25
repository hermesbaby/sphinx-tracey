# Software test specification

**DR;TL:** Verify each requirement with deterministic fixtures, actual Sphinx builds and inspected model/link outputs. Historical feasibility does not equal acceptance.

Status: specified, not executed against production implementation. Test cases reference full requirement IDs. Use unit tests for lexical/model logic and integration/E2E for actual parser lifecycle, files, builders, inventory and installation. Include negative controls; one case can contain independent subfixtures.

| ID | Scenario and input | Expected result | Verifies |
|---|---|---|---|
| ^TST-01 | Leading/trailing anchors in single and multiline paragraphs; wrapped lines, punctuation and escapes | Equivalent full scope and exact identity, authored placement preserved; no substring recognition | REQ-001, REQ-002, REQ-003, REQ-022 |
| ^TST-02 | Middle, detached-forward, stranded, repeated, trailing-separator, slash, multiple anchors | Correct diagnostic and source span; no recovered reference or allocation; strict failure | REQ-001, REQ-002, REQ-004, REQ-021 |
| ^TST-03 | ATX/Setext headings, title, nested/adjacent sections, figures and tables | Whole correct section, no inferred edges; innermost owner; unsupported Setext association warns | REQ-003, REQ-004, REQ-015 |
| ^TST-04 | Ordered/unordered/task lists, nested item, later paragraph, whole list | Correct containment and independent inner artifact; no physical line scope | REQ-003, REQ-004, REQ-015 |
| ^TST-05 | Row first/last column, one-column, multiple cells, middle/header, two row anchors, whole table | Outer placement accepted; invalid positions diagnosed; table and row scope distinct | REQ-002, REQ-003, REQ-004 |
| ^TST-06 | Blockquote, callout, MyST admonition/div, definition list, footnote, figure, fenced/indented code and display math external anchors | Scope matches normative table; protected inside content; no forward/cross-container attachment | REQ-002, REQ-003, REQ-023 |
| ^TST-07 | Literal/code/math, escapes, native targets, URL/link/image, YAML, HTML, strikethrough, footnotes, wikilinks and substitutions | Native syntax unchanged; no accidental definition/reference, no nested links | REQ-002, REQ-023, REQ-024, REQ-036 |
| ^TST-08 | Same exact ID vs case-only difference, delimiter variants, cross-file relocation | Exact duplicate invalid; case distinction retained, same slot spelling conflicts; moved identity still resolves | REQ-005, REQ-006, REQ-009, REQ-014 |
| ^TST-09 | Mixed delimiters, compound prefix, case, no separator, singleton, zero vs nonzero | Deterministic canonical family and numeric slots; no normalization of full lexical ID | REQ-005, REQ-006, REQ-007, REQ-008 |
| ^TST-10 | Forward reference, known-family unresolved, unknown unrelated and typo-shaped prose | Complete-corpus classification; unknown typo is advisory only, no slot/occurrence | REQ-007, REQ-009, REQ-014, REQ-020 |
| ^TST-11 | Zero-suffix requests against empty, padded, mixed delimiter and growth families; unresolved reserved slots | Sequential deterministic allocation; max width and authored delimiter preserved; completed numbers unchanged | REQ-008, REQ-009, REQ-010, REQ-011 |
| ^TST-12 | Multi-file batch in shuffled order, LF/CRLF and UTF-8, nested include offsets | Same plan; only exact pending token bytes edit; dry-run/no-op preserves files | REQ-011, REQ-012, REQ-013, REQ-036 |
| ^TST-13 | Live saves, pending read-only build, malformed baseline, concurrent writer, unsafe symlink, partial write | Convergence; read-only no writes; unsafe plan aborts; partial edit explicitly reported | REQ-002, REQ-012, REQ-013, REQ-041 |
| ^TST-14 | Parent/child artifact references, explicit subject different from owner, unowned mention | Innermost ownership, no inheritance; typed subject independent; no implicit hierarchy | REQ-014, REQ-015, REQ-016 |
| ^TST-15 | Active, inverse, neutral, multilingual, multi-target, Oxford comma and additive separators | Canonical direct edges, neutral only unambiguous, equivalent dedup with all provenance | REQ-016, REQ-017, REQ-019 |
| ^TST-16 | Complete declaration before/after anchor; prose, conditional/negated phrases, unresolved endpoint, missing subject | Same typed edges at both placements; no unrestricted NLP; diagnostics and no invalid edge | REQ-014, REQ-016, REQ-017, REQ-019 |
| ^TST-17 | Relationship column headers, mixed explicit/cell styles, multiple columns, neutral, empty/conflicting/invalid cell | Correct row subject and edge direction; conflict/malformed diagnostics; empty yields no edge | REQ-016, REQ-017, REQ-018 |
| ^TST-18 | Similar family/case/transposition, alternate delimiter and ordinary sequential numeric variation; realistic ISO/UTF identifiers | Advisory suggestions ranked deterministically; suppress numbering noise; no fuzzy semantics or auto edits | REQ-020, REQ-021, REQ-042 |
| ^TST-19 | Real HTML/PDF with uppercase/lowercase IDs, row/section anchors, native labels, collisions and numbered figures | Distinct visible IDs and actual link destinations; correct native labels; no invalid bookmark/TOC markup | REQ-005, REQ-022, REQ-023, REQ-024 |
| ^TST-20 | Index/list/next-ID/matrix, no matches, filter and numeric sort, backlinks, incoming/outgoing constraint | Deterministic views, no generated authored occurrences, no claim of successful execution | REQ-025, REQ-026, REQ-027 |
| ^TST-21 | Manual retirement, singleton, unreferenced objects, self-reference and cycle | Slots reserved when retained; allowed graph cases; no special retirement mechanism | REQ-009, REQ-027, REQ-028, REQ-041 |
| ^TST-22 | Git inventory matching/default branches and missing artifact in existing matching snapshot | Directory snapshots, exclusive fallback; no per-artifact fallback; local gets current corpus | REQ-029, REQ-030, REQ-031 |
| ^TST-23 | Cross-project duplicate, family collision, old self-snapshot and external target with/without destination | Global ambiguity diagnosed, no silent precedence; valid external exact link or missing-destination warning | REQ-005, REQ-009, REQ-031, REQ-035 |
| ^TST-24 | Offline with/without cache, invalid login, stale/corrupt snapshot | Warnings and usable local build; strict fails; no fabricated synchronization | REQ-021, REQ-032, REQ-035 |
| ^TST-25 | Committed clean successful build, dirty preview, invalid build, detached branch uncertainty | Eligible committed snapshot publishes automatically; dirty/failed/ambiguous state does not publish; provenance | REQ-029, REQ-033, REQ-041 |
| ^TST-26 | Concurrent unrelated updates, conflict on same branch, stale revision, push/auth failure, independent branch allocation | Preserve unrelated snapshots, no force push, refuse stale/conflicting state, retain old valid publication | REQ-032, REQ-033, REQ-034 |
| ^TST-27 | Repeat include, conditional/substitution artifacts, file rename/move/add/delete | Supported provenance; reject repeated/unsupported definitions; consistent model | REQ-036, REQ-037 |
| ^TST-28 | Clean vs incremental vs parallel on source/config/snapshot changes | Equivalent model/diagnostics and affected actual output; no stale links/views | REQ-025, REQ-037, REQ-042 |
| ^TST-29 | Linux and Windows matrix, installed package without uv or PDF toolchain, strict docs using candidate and filetree virtual pages; exercise Git dependency when filetree is unavailable on PyPI | Supported dependency matrix documented, standalone runtime works; Git dependency pinned and locked, real HTML/PDF with both extensions, no virtual authored semantics | REQ-038, REQ-040, REQ-041 |
| ^TST-30 | ChronVer valid/invalid dates, sequence, wrong branch reachability, dev commit, wheel/sdist/rebuild, publish gating | Exact normalized metadata, no dev/failed builds publish, tested artifacts only, immutable provenance | REQ-039, REQ-040 |
| ^TST-31 | Larger realistic project, shuffled document discovery, repeated diagnostics and threshold calibration | Deterministic bounded suggestions, measured runtime/memory/precision, documented acceptance thresholds | REQ-007, REQ-020, REQ-021, REQ-037, REQ-042 |

## Verification approach

- Unit: grammar, token boundaries, family/slot semantics, ownership, direction, edge deduplication, similarity ranking, inventory schema and allocation plans.
- Integration: actual MyST/Sphinx documents, native targets, complex contexts, source positions and edits, local disposable Git remotes, CI-compatible auth failure simulation, filetree coexistence.
- End-to-end: real HTML and LaTeX/PDF links and bookmarks, live save/rebuild convergence, clean/incremental/parallel equivalence, installation of distributions and strict dogfooding.
- Record exact Python/Sphinx/MyST versions, OS, inputs, commands, actual results and artifacts. No claim of passing from scenario specification alone.
- Use isolated temporary repositories and sources for destructive/race tests; do not run historical allocators on production documentation.
- Maintain direct test-to-requirement traces; a declared verification relation is not proof of a passing test. Before release every normative requirement has passing evidence or a formally approved change; critical feasibility gates must precede irreversible implementation commitments.
