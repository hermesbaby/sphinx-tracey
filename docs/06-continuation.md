# Continuation

**DR;TL:** The consolidated normative baseline is ready for specification review; implementation mechanisms remain gated by feasibility. Do not equate historical experiment success with production acceptance.

## Decision and evidence status

The latest accepted design decisions G-01 through G-17 supersede prior paired-exclamation/hash syntax, configurable identifier patterns, partial/physical-line scopes, forward markers, case-insensitive identities, and deferred distributed inventory. Leading/trailing caret markers, whole structural scopes, first/last table-row anchors, precise diagnostics, inferred delimiter-independent family keys, zero-only allocation, case-sensitive exact IDs, explicit relationships, similarity-only warnings, Git directory snapshots with exclusive branch fallback, offline cache and committed validated publications are the current baseline. DD-01 through DD-17 record their realization and accepted infrastructure.

The former repository was renamed sphinx-tracey-old. All 124 tracked files, including the six historical probes, code, fixture and results, have been transferred from its commit df87a17f142540311e14a2d4262e921da7df20f7 into the excluded historical archive under docs/05-feasibility. No dependency on that repository is required to read those preserved artifacts. Do not delete the archive when deleting the old repository. Original paths and blob hashes are preserved; logs still refer to temporary files not committed to that repository. This is a complete tracked-file snapshot, not an archive of the former Git history.

The previous document landscape and old requirement numbers have been superseded, not silently renumbered in a running production registry: this is a fresh pre-implementation baseline. Read prior decisions via this consolidation and the migration notes, not as alternative authoring syntax.

## Open technical decisions

| ID | Question and resolution gate |
|---|---|
| ^OD-01 | Stable MyST parser integration, protected contexts, numeric-only lexical safeguard, compound family key refinements, supported versions and precise Setext handling: EXP-01, EXP-02. |
| ^OD-02 | Scope/source provenance for complex nested tables/captions/containers, includes and exact node mapping: EXP-02. |
| ^OD-03 | Case-sensitive native anchors, collisions, native label interoperability, PDF destinations and safe heading links: EXP-03. |
| ^OD-04 | CLI/authoring interface, exact allocation/editor races, Windows lock and per-file replacement: EXP-04. |
| ^OD-05 | Sphinx lifecycle, cache schema, invalidation, worker merge and stale removed outputs: EXP-05. |
| ^OD-06 | Git cache path, snapshot schema, safe project/branch encoding, detached CI resolution, auth, revision ancestry, synchronized update/retry algorithm and destination handling: EXP-06. |
| ^OD-07 | RapidFuzz scorer, conservative candidate discovery, thresholds, tie-breaking/limits and workload performance acceptance: EXP-07. |
| ^OD-08 | Public configuration/directive names, exact JSON schema/failure export policy, diagnostic-to-Sphinx logger mapping and release dependency matrix: detailed design and EXP-01, EXP-02, EXP-03, EXP-04, EXP-05, EXP-06, EXP-07, EXP-08. |
| ^OD-09 | Filetree coexistence, native TOC fallback and eventual strict dogfood build: EXP-08. |
| ^OD-10 | PyPI package name/publisher setup, protected tags, full CI and actual release smoke evidence: before release. |

Proposed refinements: preserve internal segment boundaries while normalizing delimiter type in numbered families, and separate singleton from numbered keys; the requirements provisionally exclude numeric-only numbered identifiers. These are explicitly identified so they can be reviewed rather than silently assumed. Previously supported first-free allocation or arbitrary conjunction options are optional, not default and not needed for first-release acceptance unless made explicit in detailed design.

## Remaining implementation gates

1. Review and baseline the consolidated normative specification; verify every requirement has a planned test.
2. Execute critical feasibility experiments against latest syntax and semantics, recording actual outputs and limitations.
3. Finalize production module interfaces and supported dependency/platform matrix.
4. Implement production package, infrastructure and automated tests; use uv/ChronVer infrastructure pattern from sphinx-filetree.
5. Dogfood progressively; verify strict HTML and actual PDF with both extensions and independent automated tests.
6. Verify clean/incremental/parallel equivalence, safe source/inventory updates, package metadata and Linux/Windows acceptance.
7. Publish only validated release tag artifacts using the protected PyPI workflow.

No implementation, release tag, package publication or successful new feasibility run is claimed by this documentation change.

## Baseline checks (documentation only)

Static check: 125 distinct active specification item definitions, 42 requirements and 31 planned verification scenarios, each requirement referenced by at least one test; no duplicate IDs, unknown requirement references in the test specification or missing active-document relative links. Bootstrap conf.py syntax compiled. The historical tracked-file snapshot comprises 124 files with original Git blob SHA verification. A strict Sphinx HTML build was attempted using the offline dependency cache, but Sphinx/MyST were unavailable; no rendered HTML or PDF check was completed in this environment. These results do not constitute production Tracey verification.
