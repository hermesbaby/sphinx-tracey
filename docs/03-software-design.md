# Software design

**DR;TL:** Use one source-aware recognizer and structural scope adapter, an exact identity registry and directed relationship model, a deterministic allocator, and a Git snapshot adapter. Reuse Sphinx's native nodes, collectors and builders. Keep similarity strictly diagnostic.

Status: accepted and implemented, 2026-12-26. Normative behavior is in the [requirements](02-software-requirements.md). The code and its tests cite the items of this document.

## 1. Context and component model

The author writes Markdown and saves in a Git worktree. Sphinx/MyST parse source; Tracey interprets eligible syntax and structural scope, produces a registry and occurrence/edge model, and renders native references, views and exports. The optional Git adapter imports and publishes project/branch snapshots. The allocation CLI/pre-build workflow reuses the same recognition contract and is the only component authorized to edit source tokens.

```{figure} _figures/components.*
:alt: Data flow between the modules, the sources, Git and the Sphinx builders

Components and data flow
```

The registry and the relationship core are independent of any builder, and even of Sphinx. Generated links and labels are never authored occurrences.

## 2. Terminology and model

| Term | Definition |
|---|---|
| Identity | Exact, case-sensitive full identifier; independent of location. |
| Family | Canonical key of numbered kind + segmented prefix, or singleton kind + exact non-numbered identity; delimiter kind is irrelevant to numbered family key, not exact identity. |
| Numeric slot | Family key plus integer suffix, independent of zero padding. Zero denotes pending request, not a completed slot. |
| Scope | Whole Markdown structural element associated with a definition. |
| Occurrence | Authored bare reference and its source/instance provenance. |
| Containment | Strict structural inclusion metadata, not engineering trace. |
| Typed edge | Canonical source, relationship type, target, with authored occurrence evidence. |
| Snapshot | Validated committed source revision of one project/branch, containing artifact inventory and resolvable metadata. |
| Effective inventory | Current local definitions plus exactly one selected external snapshot per project. |

Store definitions with authored ID, family kind/key, numeric suffix/width, document instance, physical source path, exact anchor range, content scope range/structural node and native destination. Parent metadata is the closest strictly enclosing identified scope. Store direct generic/typed edges and their provenance separately. Use half-open internal offsets with one-based diagnostics; preserve physical UTF-8 bytes and line endings for edits. Never expose a structural parent as a semantic edge or infer transitive edges.

## 3. Consolidated design decisions

| ID | Decision and rationale | Related requirements |
|---|---|---|
| ^DD-01 | Single caret definition and bare references; primary source remains Markdown. Trailing syntax aligns where possible with Foam/Obsidian; leading syntax improves engineering readability. Neither full Wikilink semantics nor legacy paired punctuation is adopted. | REQ-001, REQ-002, REQ-023 |
| ^DD-02 | Structural whole-block scopes; leading/trailing boundaries, row first/last column, whole sections, restricted detached backward anchor. No physical line fragments, sentence interpretation, or forward attachment. | REQ-003, REQ-004 |
| ^DD-03 | Exact case-sensitive identity/resolution and global unambiguity. Delimiter-independent numbered family keys, different lexical IDs are never aliases. | REQ-005, REQ-006, REQ-031 |
| ^DD-04 | Two-pass corpus and inventory discovery, zero-only numeric allocation, deterministic family width and slots, singleton IDs. Bare unknown family candidates are diagnostic only. | REQ-007, REQ-008, REQ-009, REQ-010 |
| ^DD-05 | Explicit source edits only; live pre-build allocator, byte-preserving replacement, no completed-ID renumbering, manual retirement, no central allocator. | REQ-011, REQ-012, REQ-013, REQ-028 |
| ^DD-06 | Innermost scope owns occurrences; explicit subjects control typed edge endpoints; document nesting produces no semantic edge. | REQ-014, REQ-015, REQ-017 |
| ^DD-07 | Controlled complete relationship declarations, all table variants, localized vocabulary, type-directed neutral resolution, optional constraints. No natural-language interpretation. | REQ-016, REQ-018, REQ-019, REQ-027 |
| ^DD-08 | RapidFuzz similarity is a deterministic diagnostic only; avoid ordinary within-family numeric warnings and unrelated technical text. | REQ-020, REQ-042 |
| ^DD-09 | Visible authored placement; native Sphinx links/labels and native numbering; builder-independent model and actual HTML/PDF destinations. | REQ-022, REQ-023, REQ-024 |
| ^DD-10 | Derived model/exports, next-ID view, indexes/backlinks/list/matrix and filters. No persisted secondary engineering database. | REQ-025, REQ-026 |
| ^DD-11 | Git inventory URL only, automatic synchronization, project and branch derived; directory-level snapshots on one inventory branch; same-branch/default-snapshot fallback. No per-artifact fallback. | REQ-029, REQ-030, REQ-031 |
| ^DD-12 | Offline cache with warnings, validated committed publications, safe concurrency, no force push, no stale overwrite; explicit branch collision remediation. | REQ-032, REQ-033, REQ-034, REQ-035 |
| ^DD-13 | Incremental and parallel correctness from first release; deterministic diagnostics; source/include provenance and conditional-content restrictions. | REQ-021, REQ-036, REQ-037 |
| ^DD-14 | Adopt filetree development infrastructure: uv, committed lock, pytest, Sphinx/MyST, Linux/Windows matrix, MIT, actual PDF verification. | REQ-038, REQ-039 |
| ^DD-15 | Git-tag-authoritative ChronVer, global release counter, setuptools-scm dynamic PEP 440 versions, immutable tags. | REQ-039 |
| ^DD-16 | Only publish exact validated tag artifacts after tests, using PyPI Trusted Publishing and protected environment. | REQ-039 |
| ^DD-17 | Dogfood both filetree and Tracey; use filetree directly from its Git repository if unavailable on PyPI; strict self-documentation HTML/PDF with release candidate mandatory, not a replacement for tests. | REQ-040 |

## 4. Architecture decision records

### ^ADR-001 — Structural scope rather than lexical fragments

Accepted. Previous definitions with paired exclamation marks and partial physical-line scopes made flexible authoring possible but tied semantics to wrapping and complicated association. Caret syntax with both boundary placements retains the useful conventions of knowledge-management tools while allowing row and section artifacts. Reject implicit forward attachment; keep selected detached backward rules. Consequence: two requirements within one paragraph need distinct structural blocks; editing whitespace must follow Markdown structure. See DD-01 and DD-02.

### ^ADR-002 — Family equivalence is not identity equivalence

Accepted. Exact case-sensitive references avoid accidental semantic aliasing. Delimiter normalization is only for family number spaces. For example, `REQ-001` and `REQ_001` differ lexically but cannot both occupy family REQ slot 1. A singleton REQ is distinct from the numbered family key REQ. Similarity suggestions are advisory. See DD-03, DD-04 and DD-08. Preserving internal segment boundaries and distinguishing family kinds was proposed as a refinement; both are implemented.

### ^ADR-003 — Git-based distributed inventory

Accepted. Earlier designs deferred external traceability or considered separate inventory Git branches mirroring source branches. Directory snapshots allow one consistent repository view, different source branch names and release branches with no merges back to main. Matching snapshot has exclusive precedence, then default snapshot only if matching snapshot absent. A deleted artifact does not silently reappear. A single optional URL replaces configurable inventory type/protocol/project/branch/mode. No central number reservation service; accept independent branch allocation conflicts and diagnose when observable. See DD-11 and DD-12.

### ^ADR-004 — Explicit semantic claims

Accepted. Containment, generic reference mentions, typed edges and verification evidence are independent. Require explicit controlled relationship declarations, allow grammatical active/inverse directions and optional family signatures. No NLP or AI inference. See DD-06 and DD-07.

### ^ADR-005 — Native Sphinx and dogfooding

Accepted. Reuse native reference and builder machinery rather than injecting HTML or replacing Sphinx's documentation pipeline. Validate real PDF destinations. Use the project itself as a living corpus together with sphinx-filetree, but bootstrap without unimplemented Tracey features. See DD-09 and DD-17.

### ^ADR-006 — Narrow parser hook and semantics from the document tree

Accepted, resolves OD-01 and OD-02. A caret cannot be recognized in the finished document tree, because Markdown has removed the escapes by then. A preprocessor of the source text cannot know which text is code, a link or a table. Therefore, recognition is divided:

- **Tokens:** One inline rule consumes the caret candidates inside the native MyST parser. Two core rules keep escapes and protect strikethrough text and raw links.
- **Tree:** A transform derives scopes, mentions and declarations from the resulting document tree, where all directives, includes and nested structures are already expanded.

MyST-Parser offers no extension point for additional Markdown rules. `MystParser.parse` creates its Markdown parser through a function in its module. Tracey derives a parser class whose copy of this method finds an extended function instead. MyST itself is not patched, and an incompatible version fails at import with a clear message. Alternatives: a full copy of the method, which diverges between MyST versions, and replacing the function globally, which affects other users of MyST. Consequence: `parser.py` depends on MyST internals, the supported versions have an upper bound, and CI covers the oldest and newest ones.

### ^ADR-007 — The allocator runs Sphinx

Accepted, resolves OD-04. The allocation command reads the documentation with the real Sphinx application, the project's `conf.py` and a builder without output. Thus it shares the recognition, exclusions, includes and scopes with every other build by construction. A separate scanner would be faster, but could edit a caret in a code block or miss an include. Consequence: the command needs as long as reading the documentation. A cache directory (`-d`) limits this to the changed documents.

## 5. Public interfaces and internal organization

The [user guide](01-user-guide.md) is the reference of the settings, directives, commands and diagnostics. These interfaces are public:

| Interface | Stability |
|---|---|
| Settings `tracey_*`, directives `trace-*`, command `sphinx-tracey` | Changed only with a note in the release |
| Diagnostic codes | Stable, because projects suppress and evaluate them |
| `tracey.json` and `snapshot.json` | Versioned by `schema_version` |
| CSS classes `tracey-*`, HTML anchors equal to the identifiers | Stable |
| Python modules | Internal |

| Module | Responsibility | Sphinx |
|---|---|---|
| `syntax.py` | Grammar of identifiers, token boundaries, families | no |
| `relationships.py` | Vocabulary and grammar of declarations | no |
| `similarity.py` | Similar families, ranked suggestions | no |
| `diagnostics.py`, `model.py` | Codes, severities, facts and model | no |
| `registry.py` | Derivation of the model from the facts of all documents | no |
| `sources.py` | Exact positions in physical files | no |
| `parser.py` | Hook into MyST-Parser | MyST |
| `collector.py` | Scopes, mentions and declarations of one document, link destinations | yes |
| `domain.py` | Storage in the environment, native labels, invalidation | yes |
| `links.py`, `views.py`, `export.py` | References, generated views, JSON builder | yes |
| `git.py`, `inventory.py` | Git commands, snapshots, selection and publication | log only |
| `allocation.py`, `cli.py`, `locking.py` | Plan and safe edits, command, advisory locks | command |
| `extension.py` | Registration and validation of the settings | yes |

## 6. Algorithms and lifecycle

### 6.1 Discovery and resolution

1. The parser marks each caret candidate and remembers for each inline content its file, line, text and table cell.
2. The collector runs after parsing and before translation. It rejects malformed, generated, conditional and misplaced anchors, assigns the others to a structural element, and rejects elements with several anchors.
3. For each eligible text, the collector stores every identifier-shaped word with its owner and position. Nearly all words of a text are identifiers by the grammar. Therefore they are stored in a compact form and only the complete registry decides which of them are references.
4. A second transform adds the link destinations, after translation has replaced the texts.
5. When all documents are read and merged, the registry derives the model: unique identities, number spaces, external artifacts, references, typed edges, similarity and constraints.
6. Before a document is written, its texts are searched again for the words that the model contains. They become native reference nodes.

The family key of `REQ_CAMERA.001` is (numbered, REQ, CAMERA), and that of the singleton `REQ` is (singleton, REQ).

### 6.2 Source positions

MyST knows the lines of blocks, but not the columns, and for some directive arguments and options only an approximate line. Therefore, the text of an inline content is searched in the physical file, starting at the reported line. Table cells are found by their index. An anchor has an exact position only if the bytes at the result are exactly its token. Otherwise the allocator refuses to edit it. This also covers extensions that change the text before it is parsed.

### 6.3 Allocation

The plan sorts the pending requests by path and position and assigns the highest occupied number of the family plus one. Unresolved references and external artifacts occupy numbers. The width is the maximum of the existing members, the request and the necessary digits.

Before the first write, the command holds a lock against other allocators, refuses any unsafe finding, compares the checksums of all files with definitions, resolves symbolic links and rejects files outside of the Git worktree. Each file is replaced atomically through a temporary file in the same directory, after another checksum comparison. A failure reports the completed files, because several files cannot be replaced atomically together. The remaining window between comparison and replacement, and unsaved buffers of editors, are inherent risks (RSK-004).

### 6.4 Similarity

RapidFuzz computes edit distances including transpositions. General thresholds are unusable for short identifiers: `HWREQ` and `SWREQ` differ by one letter, just like a typing error. Therefore, families are compared segment by segment with the rules in the requirements. An index of deletion variants finds the candidates, so that not all pairs are compared. See EXP-07.

### 6.5 Git inventory

~~~text
projects/
    <encoded-project>/
        <encoded-branch>/
            snapshot.json
~~~

Project and branch names are percent-encoded, including dots. All operations use a bare cache repository, so that these names never become local paths.

**Reading:** `git ls-remote` determines the default branch, and a shallow fetch updates the cache. A snapshot is validated completely before use. An invalid matching snapshot is reported and not replaced by the default one.

**Branch of the sources:** The checked-out branch, or for a detached checkout the context of GitHub Actions or GitLab CI, provided that its commit is the checked-out one. Pull requests use their source branch for reading only.

**Publication:** The new snapshot is committed on top of the fetched revision, changes exactly one file and is pushed without force. If another project was faster, the push fails, and the sequence is repeated up to five times. A snapshot is replaced only if its commit is an ancestor of the current one. After a branch was rewritten, its directory must be removed from the inventory once. A different source repository with the same project name is a conflict.

**Security:** Git runs without prompts and with a time limit. Messages contain no credentials. Destinations from foreign snapshots must be HTTP or HTTPS addresses, and titles are inserted as text.

### 6.6 Sphinx lifecycle

The facts of the documents are stored in a Sphinx domain. Sphinx purges, merges and pickles them with the environment. The model is derived again in every build, so that all diagnostics are reported each time and incremental, parallel and clean builds agree. A fingerprint per document contains the destinations and titles of its references, and the whole model for documents with views. Only documents with a changed fingerprint are written again.

Link destinations are the identifiers themselves, in their authored case. Native identifiers are always in lower case; in case of a conflict, Tracey adds the prefix `tracey-`. Sections, figures, tables and listings carry the destination directly, other elements get a native target node, which all builders understand. In addition, native labels are registered for roles such as `ref`. An authored label with the same name is never replaced.

## 7. Infrastructure, versioning and publication

The infrastructure follows the [sphinx-filetree infrastructure and release design](https://github.com/basejumpa/sphinx-filetree/blob/main/docs/03-software-design.md#71-project-infrastructure-and-technology). Use Python, Sphinx, MyST, RapidFuzz, Git, MIT license, uv as single environment/dependency/package workflow, committed uv.lock, pytest, GitHub Actions. CI covers Linux and Windows with the versions in the [test specification](04-software-test-specification.md#supported-versions), and compiles actual PDFs with TeX Live on Linux. Ruff provides static checks. Installed users need neither uv nor a PDF toolchain for ordinary package use.

~~~text
sphinx-tracey/
    README.md
    LICENSE
    pyproject.toml
    uv.lock
    src/sphinx_tracey/
    tests/unit/
    tests/integration/
    tools/chronver.py
    tools/check_pdf.py
    tools/benchmark.py
    docs/
    .github/workflows/ci.yml
    .github/workflows/release.yml
~~~

Use uv sync --locked, uv run pytest, uv run sphinx-build, uv build and uv publish. Reuse filetree release tooling where applicable rather than invent a divergent procedure. Project-specific ChronVer tag format `vYYYY.MM.DD.i`: UTC real calendar date, nondecreasing dates, globally increasing positive counter starting at one, independent of workflows, never resets at date boundary; allocated when tagging even if release fails. Git tags are immutable version authority. setuptools-scm derives PEP 440 package version (e.g. `v2027.01.05.2` -> `2027.1.5.2`); no manually maintained source/pyproject version. Untagged dev builds never publish. GitHub run ID/number/attempt are provenance only. Wheel and sdist metadata agree, including sdist rebuild without .git. chronver.py validates calendar/counter and reachability from origin/main.

1. Push strict release tag; validate calendar, counter sequence, unique immutable identity, reachability from origin/main; fetch complete required history, fail closed.
2. Test exact commit across required Linux/Windows matrix, incremental and parallel cases, real HTML/PDF, strict self-documentation builds and independent unit/integration suites.
3. Build wheel/sdist once, verify normalized version metadata, install/smoke-test both, retain exact tested artifacts.
4. Separate protected publishing job downloads those artifacts and runs uv publish using PyPI Trusted Publishing OIDC, minimal job-only publication authority. No ordinary PR/branch publication.
5. Record tag, commit, test results and workflow provenance. Retry failed publication only same version/artifacts when possible; corrections require new tag. Never replace published version with different content. Protect tags; configure PyPI publisher and GitHub release rules first.

### Development and maintenance workflow

During development of the first production-grade version, make incremental commits for minor steps and use feature branches for major steps. Integrate completed feature branches directly into the default branch (main) after successful applicable tests; no pull requests during this phase. Keep commits coherent and reviewable, preserve the history of incremental work and keep the default branch buildable. The implementation and release acceptance gates remain mandatory.

Once the first production-grade version has been accepted and the maintenance phase begins, switch to a pull-request workflow: changes are developed on branches, reviewed and checked by CI before merging into the default branch. Configure repository protections to support this workflow at the transition. The release tag and publication procedure remains unchanged.

Create and maintain a root CONTRIBUTING.md linked from README, covering onboarding, development commands, conventions, tests and traceability, the two-phase contribution workflow, documentation/evidence, and release procedure. Its creation and verification are mandatory tasks in the [continuation](06-continuation.md).

### Dogfooding

Obtain sphinx-filetree from PyPI when available; if it is not available on PyPI at the time, use its [Git repository](https://github.com/basejumpa/sphinx-filetree) as a direct documentation/development dependency, pinned to a specific Git commit and recorded in uv.lock. This is not a production runtime dependency of sphinx-tracey. CI and the release workflow build this documentation under strict HTML and actual PDF with both extensions, and check the links of the PDF. A constraint requires that a scenario verifies each requirement. Documentation artifacts exercise row/heading scopes and test coverage; examples remain literal. This is supplementary integration evidence, not independent exhaustive verification.

## 8. Explicit risks

| ID | Risk | Mitigation |
|---|---|---|
| ^RSK-001 | Nonstandard caret parsing damages native syntax, link boundaries or offsets. | ADR-006: additions to the native parser only, upper version bounds, version matrix, TST-01, TST-02, TST-07. |
| ^RSK-002 | Nested directives, rows, includes and virtual indexes are assigned wrong scope. | Scopes from the expanded document tree, unsupported contexts are errors, TST-03 to TST-06. |
| ^RSK-003 | Native labels normalize case or PDF links target wrong anchors. | Destinations in authored case, conflicts with native labels reported, links in HTML and compiled PDF checked by TST-19. |
| ^RSK-004 | Source editing races, unsafe symlinks, unsaved buffer overwritten or rebuild loop. | Checksums, lock, exact-token check, atomic replacement of single files, TST-12, TST-13. Unsaved buffers remain the responsibility of the author. |
| ^RSK-005 | Dirty cache/parallel state hides missing references or stale outputs. | Model derived in every build, comparison with clean builds for each kind of change, TST-28. |
| ^RSK-006 | Inventory publishes conflicting, stale or incomplete data; offline builds misleading. | Eligibility rules, provenance, no force push, visible cache use, TST-24 to TST-26. |
| ^RSK-007 | Similarity warnings flood engineering text or miss significant case/typo issues. | Rules that prefer precision, measured with typical identifiers and prose, TST-18, TST-31. |
| ^RSK-008 | Independent branch allocations collide when merged. | Duplicates are reported after the merge; completed identifiers never change automatically. |
| ^RSK-009 | External project key collision, detached HEAD or unsafe path encoding. | Encoded names in a bare repository, comparison of the source repositories, no publication without a known branch, TST-22, TST-25, TST-26. |
| ^RSK-010 | Filetree virtual docs or generated navigation affect trace discovery. | Documents outside of the sources are not interpreted, TST-29. |
| ^RSK-011 | Release artifact metadata or publishing identity diverges. | Strict tags, exact version check, smoke test of the artifacts that are published, TST-30. |
| ^RSK-012 | Historical feasibility outputs unavailable or use superseded semantics. | The experiments were repeated with the current syntax; the [feasibility report](05-feasibility/index.md) separates old and new evidence. |

The [continuation](06-continuation.md) lists the known limitations and the resolved questions.
