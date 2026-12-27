# Tracey Interchange Format

**DR;TL:** The target architecture uses one open, version-aware JSON format for local semantic exports, cross-project inventory exchange and independent tooling. It references authored scopes precisely rather than replicating their contents by default, allows explicitly requested content embedding and reuses relevant standards without requiring their entire infrastructure.

Status: accepted architecture and approved Release 1 scope, 2026-12-27. This document consolidates the approved concept; it is not evidence that the new format is implemented. The current local model export and the current Git inventory snapshot remain the production contracts until the migration is designed, specified, tested and integrated. The formal schema, command syntax, format identifier and publication policy details still need implementation. See ADR-014 through ADR-019 and the [continuation](06-continuation.md).

## Purpose and interoperability

The authored engineering sources remain the single source of truth. Artifact identities and relationships are derived from supported document structures and explicit authored claims. An exported index is read-only derived information, not a second editable requirements database. No new author annotations, mandatory configuration, web service or proprietary tool are required.

The proposed Tracey Interchange Format (TIF) is application-independent. A tool should be able to consume it without Sphinx, MyST, Python, an inventory synchronization or the original source repository. Source retrieval is a separate operation requiring access to the referenced version. This is complementary to the [evolution strategy](09-evolution-strategy.md) and [traceability explorer](10-traceability-explorer.md).

~~~{figure} _figures/interchange-architecture.svg
:alt: Authored Git documents feed the semantic model, which produces one Tracey interchange format; local consumers and the shared Git inventory use that same format, while diagnostics can be exported as SARIF.
:width: 100%

One derived semantic model and interchange format, multiple consumers and an independent diagnostics adapter.
~~~

| Standard                                                                                                                | Decision and boundary                                                                                           |
| ----------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12)                                                      | Specify the syntax and structural constraints of the independent Tracey format.                                 |
| [SARIF 2.1.0](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html)                                         | Reuse relevant location, revision and execution concepts without adopting the entire analysis-result schema.    |
| [OSLC Configuration Management](https://docs.oasis-open-projects.org/oslc-op/config/v1.0/oslc-config-mgt.html)          | Align concept versus version resource semantics; evaluate established relationship vocabularies.                |
| [SLSA provenance](https://slsa.dev/spec/v1.2/provenance) and [in-toto](https://in-toto.io/)                             | Align build provenance; separate a future signed attestation from ordinary metadata.                            |
| [W3C PROV](https://www.w3.org/TR/prov-o/)                                                                               | Use entity, activity and derivation terminology where useful, without requiring an RDF infrastructure.          |
| [OMG ReqIF](https://www.omg.org/spec/ReqIF/)                                                                            | Candidate optional import/export adapter; do not make a ReqIF payload the canonical model.                      |
| [ASAM ATX](https://www.asam.net/standards/detail/atx/)                                                                  | Candidate test-management interoperability, not a dependency of the first interchange increment.                |
| [ISO 10303-233](https://www.iso.org/standard/55257.html)                                                                | Broader systems-engineering exchange standard; no implementation commitment.                                    |

The format is not a SARIF extension or a claim of OSLC, SLSA or other standards compliance. The format adopts fields only with their original meanings and defines Tracey-specific concepts explicitly. In particular, a SARIF artifact is a resource such as a file, whereas a Tracey artifact is an identified engineering information chunk. A real SARIF diagnostic export is a separate adapter and must pass SARIF conformance checks.

## Format contract

| Property      | Direction                                                                                          |
| ------------- | -------------------------------------------------------------------------------------------------- |
| Suffix        | `.tracey.json` (for example, `bodyloop.tracey.json`); ordinary JSON tools remain useful.           |
| Serialization | UTF-8 JSON with a version-specific schema reference in each document.                              |
| Formal schema | JSON Schema Draft 2020-12, a public immutable version-specific identifier and an offline copy.     |
| Versioning    | Independent of package ChronVer; do not reuse an incompatible existing schema version.             |
| Identity      | Stable project identity and artifact ID; separate source-revision and build identities.            |
| Export unit   | Project-wide by default; optional document selection is a projection with explicit completeness.   |
| Validation    | Structural schema validation and additional semantic validation; neither requires a new build.     |
| Consumers     | CLI, explorer, CI, report generators and external producers/consumers.                             |

A stable schema URL and package-distributed copy allow ordinary JSON editors to offer completion and validation. The schema declaration is part of the interchange contract. The file suffix alone does not establish validity. Neither the illustrative filename nor a schema URL in an example implies a published artifact.

The logical model includes project information, schema metadata, source and build provenance, artifacts and scopes, containment, occurrences, direct typed and generic relationships with evidence, pending requests, diagnostics, destinations, and explicit validity and completeness of the selected model. Authored edges, structural containment, computed backlinks and analysis findings remain distinct. Semantic model readers need no Sphinx build; source resolution is separate.

## Precise source identity and scope

Persistent identity answers which artifact this is; a revision-specific source reference answers where the authoritative information at a particular version is located; build provenance identifies the execution that produced the model. Renames, moves, reflow and new builds do not themselves create new identities.

~~~{figure} _figures/interchange-versioned-scope.svg
:alt: A persistent artifact points to two Git revisions in which its text occupies different paths and half-open ranges; build executions independently reference a selected revision.
:width: 100%

Persistent artifact identity, revision-specific source location and execution identity are separate.
~~~

The design adopts SARIF-compatible source-location terminology where it fits: `versionControlProvenance`, `repositoryUri`, `revisionId`, `branch`, `revisionTag`, `artifactLocation`, `physicalLocation` and `region`. Repository identification uses stable sanitized URLs and exact full revision identifiers, not moving branch names alone. The shared inventory repository's commit is not the authoring repository's source commit. The interchange model reuses repository/revision records and defines a deterministic mapping from each source location to its owning repository record. It excludes secret-bearing remote URLs and machine-local absolute paths.

An exact textual range has all four coordinates. Lines and columns are one-based; the start is inclusive and the end exclusive. Byte offsets are zero-based; byte lengths count original physical bytes. The range representation preserves original encoding, line endings and whitespace rather than reserializing a doctree. Adopt explicit column-counting semantics (including Unicode code points versus UTF-16 code units and tabs) compatible with the selected SARIF column kind; confirm the exact contract before schema freeze. Where determinable, the export includes byte coordinates in addition to human-readable coordinates. A definition marker location is not the scope extent; detached markers must remain separately addressable.

A scope can comprise an ordered collection of ranges from different files or repositories. Included source and CSV may have format-native or discontinuous provenance. Semantic membership, physical source ranges and occurrence ownership are independent; an outer scope contains an independently identified child but does not acquire the child's references. A contiguous range spanning unrelated material is not fabricated.

Generated content (including data templates) has invocation and dependency provenance, not fabricated authored positions. Generated-content provenance tracks its format and effective rendering without identifying template text as the generated artifact's source extent. Local working-tree previews may identify modified/untracked inputs with explicit status and content identity, but must never represent them as unchanged committed bytes. Unavailable revisions fail source retrieval explicitly; no silent resolution against HEAD.

## Reference-only and content-inclusive profiles

~~~{figure} _figures/interchange-content-profiles.svg
:alt: Both export profiles carry identity, source revision, exact ranges and relationships. Only the explicitly selected content-inclusive profile adds source fragments; both refer to the authoritative authored source.
:width: 100%

Same schema and semantics; optional content is a derived representation, not a second source of truth.
~~~

The reference-only profile is the default. The content-inclusive profile explicitly embeds scoped information in native UTF-8 JSON strings, not Base64. The content-inclusive profile preserves original Markdown, caret syntax, whitespace and protected descendants where physical source ranges can be read losslessly. It uses format-aware fragments for other supported textual authoring formats, distinguishes derived/generated content from original source, and discloses unavailable bytes instead of fabricating them. Neither content inclusion nor absence changes artifact identities, scopes, containment, ownership or edges.

Content inclusion is an export-time option, not mandatory project configuration. A whole-model or filtered explicit export may opt in; the CLI syntax remains to be specified. A content digest (proposed SHA-256, with a precisely framed multi-fragment representation) can optionally detect content change or verify embedded text in either profile. Digest domain, exact bytes and treatment of generated content must be specified. It is not a substitute for repository access or proof of authenticity.

Prevent incidental replication through titles, evidence phrases, diagnostics or content-derived labels: define and validate a publication projection in addition to omitting the content field. Source references themselves can disclose sensitive metadata; repository access policy still matters.

## Distributed inventory unification

Inter-document traces within one Sphinx project are resolved from its own model. Inter-project traces are resolved using the shared Git inventory. The current implementation publishes reduced snapshot.json files and produces a separate tracey.json semantic export. The target architecture uses one interchange schema and serialization contract for these use cases.

~~~{figure} _figures/interchange-distributed-inventory.svg
:alt: Two independently built projects synchronize reference-only project and branch snapshots in a shared Git repository. The reader selects the same-name branch if present, otherwise the external project's default branch, and resolves both incoming and outgoing relationships from selected snapshots.
:width: 100%

Distributed reference-only interchange snapshots replace the separate inventory format; branch directories and exclusive fallback remain.
~~~

The target architecture retains the directory strategy and existing Git synchronization safety policy (ADR-003): one effective selected snapshot per external project, no per-artifact fallback, no old self-snapshot competing with current local definitions, no source changes or force pushes. A matching snapshot takes exclusive precedence; if absent, the selection uses the external project's default-branch snapshot. If the matching snapshot exists but is invalid or unreadable, the inventory diagnoses it rather than silently falling back. Offline cache, committed validated publishing, source revision and conflict handling remain mandatory.

The target inventory path is conceptually `projects/<project>/<branch>/project.tracey.json`; exact escaping, filename, migration and compatibility are to be specified. Automatic publication uses a reference-only projection with privacy-conscious metadata. Explicit content-inclusive exchanges are separate from routine synchronization. The inventory does not propagate imported artifacts as if locally authored or publish imported edges as local evidence. It preserves the declaring project, source revision and selected target version independently. It imports authoritative local facts of each selected snapshot, deduplicates canonical relationships with evidence and derives backlinks instead of creating inverse claims. Partial models and unavailable remote information must be identified, particularly for coverage and orphan findings.

Retain the existing language-independent identity and per-language presentation destinations for a single source revision (ADR-013). A localized build must not overwrite the authoritative semantic model with translated text or select a different branch. Reconcile concurrent language-specific destination updates atomically. Document-scoped exports must not be published as complete project snapshots.

Migration shall address reading existing snapshots without changing selected-branch semantics, mixed-version deployments, schema errors, cache invalidation, atomic publication and preventing duplicate self-snapshots. No dual-writing or switch-over policy is approved yet; existing readers and writers remain unchanged until migration acceptance.

## Build and semantic provenance

Discover project identity and version from Sphinx, source revision/branch/tag and working-tree status from Git, build invocation identity and URL from the CI environment, and tool versions from installed metadata. Include available source dependency identities and timestamps; optional information must be absent or explicitly unavailable according to the schema. Do not expose credentials, arbitrary environment dumps or secrets.

Schema and project versions remain separate from the package version and build identity. Build provider, run number, invocation ID, attempt, start/finish time and toolchain (Tracey, Sphinx, MyST, Docutils, Python, relevant adapters) are execution metadata, not engineering facts. Metadata discovery must not force CI use, network access or Git initialization for local builds. SLSA-style signed attestations are a potential separate output, not implied by unsigned JSON provenance.

A canonical semantic projection excludes execution-specific fields from equality checks; source and selected external revision information needed to reconstruct the model remains meaningful. Clean, incremental and parallel executions of the same effective authored inputs must agree on scope, identities, graph and diagnostics; translated presentation differences remain separate. A semantic digest is an optional candidate after canonicalization rules are defined.

## Validation, tooling and verification plan

JSON Schema validates shape, field types, required coordinates and supported format versions. A separate semantic validator checks unique identities, relationship endpoints, containment, coordinate order, source/repository consistency, selected branch/revision, content-to-source equivalence where the source is accessible, and validity/completeness. Successful schema validation does not certify semantic validity. Offline behavior is explicit; embedded content and untrusted input must remain data, never executable code or automatically fetched arbitrary URLs.

Examples of future CLI capabilities (not current commands): export reference-only or explicitly content-inclusive, validate a file, inspect a versioned artifact, compare artifact revisions, and emit a SARIF diagnostic report. All use the shared semantic engine and follow ADR-012. The explorer should work with reference-only data and disclose unavailable text, rather than retrieve repositories implicitly. Content-inclusive exports enable standalone previews without access to the original source.

Before changing the current interfaces, derive and approve detailed requirements and executable test scenarios for:

- Structural schema validity, offline schema use, compatibility of readers and writers, unsupported version, malformed data and graph validation.
- Exact half-open ranges, Unicode and tab semantics, CRLF and UTF-8 bytes, detached marker versus scope, nested artifacts, includes, CSV, generated content and uncommitted inputs; retrieve the exact authored version and compare independent witnesses.
- Reference-only versus content-inclusive semantic equivalence, byte-preserving content, cross-file fragments, explicit filtering and incomplete models, publication privacy and optional hash mismatch.
- Git snapshots: migration from legacy readers, matching/default branch selection, no per-artifact fallback, cross-project incoming/outgoing claims, language destinations, offline behavior, concurrency, dirty state and deterministic publication. Verify no leaked content or re-exported imported definitions.
- Metadata discovery in local and CI contexts, unavailable metadata, no secrets, semantic comparison separate from run identity, clean/incremental/parallel outputs and reproducible source resolution.
- Interoperability with a real independent JSON Schema validator and SARIF consumer; validate actual SARIF diagnostics, not the native interchange file as SARIF.

These are planned acceptance obligations, not passing tests. Extend the existing scope conformance fixtures rather than infer exact physical ranges merely from the selected doctree subtree. Feasibility work on exact mapping and complex native/generated structures remains necessary. Record implementation increments, explicit migration decisions and reproducible evidence in the continuation ledger.

## Implementation boundary

The design is intentionally separate from the current release contract. No source collection, serialization, CLI, inventory publication, schema deployment, release tag or package publication is changed by this concept document. Activate the target contract in the requirements, design, test specification and user guide together with reviewed compatibility/migration and acceptance evidence. The currently approved behavior remains authoritative until then; do not call the old format TIF-compliant.
