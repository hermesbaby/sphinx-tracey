# Software design

**DR;TL:** Use one source-aware recognizer and structural scope adapter, an exact identity registry and directed relationship model, a deterministic allocator, and a Git snapshot adapter. Reuse Sphinx's native nodes, collectors and builders. Keep similarity strictly diagnostic.

Status: accepted conceptual design, preliminary implementation mechanisms pending the feasibility gates. Normative behavior is in the [requirements](02-software-requirements.md). No production source code exists yet.

## 1. Context and component model

The author writes Markdown and saves in a Git worktree. Sphinx/MyST parse source; Tracey interprets eligible syntax and structural scope, produces a registry and occurrence/edge model, and renders native references, views and exports. The optional Git adapter imports and publishes project/branch snapshots. The allocation CLI/pre-build workflow reuses the same recognition contract and is the only component authorized to edit source tokens.

~~~mermaid
flowchart TD
    A["Markdown sources"] --> P["Source-aware MyST / structural adapter"]
    P --> D["Definitions and scope discovery"]
    I["Git inventory adapter"] --> R["Effective case-sensitive registry"]
    D --> R
    R --> X["References and relationship resolution"]
    P --> X
    R --> S["Similarity diagnostics"]
    X --> V["Native Sphinx rendering, views, JSON"]
    R --> N["Allocation planner"]
    N --> E["Explicit authoring write"]
    E --> A
    X --> I
~~~

This illustrates logical dependencies; exact Sphinx event integration is not yet fixed. The registry and relationship core must be builder-independent. Do not treat generated links or labels as authored occurrences.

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

Accepted. Exact case-sensitive references avoid accidental semantic aliasing. Delimiter normalization is only for family number spaces. For example, `REQ-001` and `REQ_001` differ lexically but cannot both occupy family REQ slot 1. A singleton REQ is distinct from the numbered family key REQ. Similarity suggestions are advisory. See DD-03, DD-04 and DD-08. Preserving internal segment boundaries and distinguishing family kinds was proposed as a refinement; carried into this baseline explicitly for review.

### ^ADR-003 — Git-based distributed inventory

Accepted. Earlier designs deferred external traceability or considered separate inventory Git branches mirroring source branches. Directory snapshots allow one consistent repository view, different source branch names and release branches with no merges back to main. Matching snapshot has exclusive precedence, then default snapshot only if matching snapshot absent. A deleted artifact does not silently reappear. A single optional URL replaces configurable inventory type/protocol/project/branch/mode. No central number reservation service; accept independent branch allocation conflicts and diagnose when observable. See DD-11 and DD-12.

### ^ADR-004 — Explicit semantic claims

Accepted. Containment, generic reference mentions, typed edges and verification evidence are independent. Require explicit controlled relationship declarations, allow grammatical active/inverse directions and optional family signatures. No NLP or AI inference. See DD-06 and DD-07.

### ^ADR-005 — Native Sphinx and dogfooding

Accepted. Reuse native reference and builder machinery rather than injecting HTML or replacing Sphinx's documentation pipeline. Validate real PDF destinations. Use the project itself as a living corpus together with sphinx-filetree, but bootstrap without unimplemented Tracey features. See DD-09 and DD-17.

## 5. Public interfaces and candidate internal organization

Enable myst_parser and sphinx_tracey in conf.py. No configured identifier type list or mandatory setup. Optional inventory setting proposed as tracey_inventory_url, containing the complete Git URL. Standard project metadata supplies project identity. Optional relationship language/vocabulary/family constraints, view formats and numeric strategy remain additive, not required for identity discovery. Exact option names and directive API are detailed-design decisions.

Proposed directives: trace-next-id, trace-index, trace-list, trace-matrix. Common filtering by family, qualifier/ID pattern, document path, scope, within/exclude-within and deterministic sorting. Matrix selects row/column families and direction; incoming means edge from column to row. Empty results readable, generated hyperlinks excluded from occurrence collection. External objects need provenance and a destination if available. Machine-readable model exports deterministic ordering and schema version; failure policy must not claim validity if errors affected semantics.

Candidate modules (not yet implemented):

~~~text
src/sphinx_tracey/
    __init__.py
    syntax.py
    scopes.py
    model.py
    registry.py
    relationships.py
    diagnostics.py
    allocation.py
    inventory.py
    sphinx_adapter.py
    views.py
    export.py
    cli.py
~~~

Do not prematurely select undocumented parser monkey patches. Establish the narrowest stable source-aware hook with EXP-01 and EXP-02. Preserve native Markdown protected constructs. Scope parser must map tokens/structured nodes to source ranges including physical includes, Unicode and CRLF. Alternate leading/trailing placements map to the same structural span but retain distinct source anchor offsets.

## 6. Algorithms and lifecycle

### 6.1 Discovery and resolution

1. Discover effective sources via Sphinx's native project inclusion/discovery semantics, including sphinx-filetree virtual documents without generating semantic artifacts from them.
2. Parse valid anchor candidates and structural scopes. Collect pending requests but keep them out of completed identity index.
3. Synchronize and select external snapshots; distinguish local current corpus from old self-snapshot.
4. Construct exact ID dictionary, family keys and integer slot sets. Reject duplicate identities/slots and invalid scopes. Freeze registry for recognition.
5. Scan eligible bare candidates with exact token boundaries. Classify exact match or known family; retain unresolved known occurrences. Unknown-family candidate similarity is a diagnostic only.
6. Attribute occurrences to innermost scope; parse full eligible declarations after removing anchor token and structural markers; apply typed predicates/headers and canonical direction.
7. Emit deterministic diagnostics and model. Render using native Sphinx cross-reference nodes where feasible. Link unresolved targets visibly without invented destination.

Family key for numbered `REQ_CAMERA.001` is (numbered, ["REQ","CAMERA"]); key for singleton `REQ` is (singleton,"REQ"). The maximal trailing decimal suffix gives integer slot, width and original spelling. Define separator punctuation boundaries using parsed source contexts. A dot/colon after bare ID may be prose punctuation; do not strip an internal separator or match a prefix within a longer valid candidate. Conservative arbitrary numeric-only safeguard is provisional (requirements grammar).

### 6.2 Allocation

Discover all definitions and recognized references, validate the baseline, collect zero-valued pending requests. Determine occupied numeric slots including valid selected external definitions and unresolved recognized references. Sort requests by normalized project-relative physical path then source offset. For each, allocate next sequential/default (or an explicitly supported alternative), reserve in memory; width max existing/request/required. Preserve exact nonnumeric spelling and delimiters. Revalidate complete plan. Lock cooperating allocators across snapshot/plan/write, compare saved byte snapshots, reject out-of-root unsafe symlinks, write atomically per file, preserve unrelated bytes. On partial write stop and report completed paths; do not claim multi-file atomicity. Unsaved editor changes and independent branches are inherent risks. No ordinary preview or release source mutation; live auto-allocation is an explicit authoring workflow. Idempotence and watcher convergence are required.

### 6.3 Similarity

RapidFuzz (MIT) is the selected library. Compare case-preserving exact identifiers and canonical numbered family shapes; case-folded comparison may aid warnings only. Use edit distance including transpositions as a candidate metric. Suppress nominal numeric-only variations in one family for near-definition warnings. For unresolved known-family occurrences, rank candidate corrections (including alternate delimiter spelling and padding). For unknown families, compare only defensible identifier-shaped lexical candidates to known family shapes; do not count them as references or numeric reservations. Prioritize precision over recall. Stable sorting/tie-breaking by exact ID and source provenance; cap suggestion count. Threshold, short-ID heuristics and workload performance must be determined empirically, not treated as semantic grammar. EXP-07.

### 6.4 Git inventory

Proposed storage shape on inventory default branch:

~~~text
projects/
    <encoded-project-key>/
        <encoded-source-branch>/
            snapshot.json
~~~

Use reversible safe encoding for branch/project path segments; slash-containing branches are not path traversal. Derive project name from standard Sphinx project; detect different source repository provenance reusing one project key. Derive current branch and remote default branch via Git; detached CI checkouts must establish the actual source branch through trustworthy CI/Git context, or warn and avoid publication if ambiguous. Do not invent a branch. Snapshot schema includes project metadata, branch/default branch, committed source revision, source repository provenance where available, model/schema version, exact exported IDs plus destinations if known, and enough family metadata for discovery. Publication destinations should use native Sphinx publication settings such as html_baseurl where valid; absence is diagnosed when an external hyperlink is needed, not filled with a guessed host. Scope/content transclusion is not promised.

Synchronize from validated cache/remote automatically; select match by source branch name then default branch per project. Never merge artifact sets across snapshots. Use cache on failure and mark stale/unavailable. Publishing uses a complete validated, clean committed source snapshot, not dirty local text. Ordinary builds are source-read-only; automatic inventory publication is a separate external side effect when configured and eligibility holds. Never publish from an invalid build. Use atomic Git commits against fetched inventory head; re-fetch, detect competing changes to same project/branch, merge unrelated updates safely, never force-push. Reject stale source revision overwrites; if ancestry cannot be safely established diagnose instead of guessing. Preserve previous valid snapshot on failure. Retry policy, credential handling, cache location/revision and schema migration require EXP-06. Do not send source contents beyond the necessary inventory fields.

### 6.5 Sphinx lifecycle

Use native environment extension data, invalidation and merging mechanisms to collect deterministic model across documents. Track affected references, generated views, label destinations and external selected snapshot fingerprint. Add/move/delete/rename and config change invalidate affected outputs; compare clean/parallel/incremental model, emitted diagnostics and actual output. Reject builder-dependent semantics; preserve native numbering, toctree behavior and builder-specific formatting. Use a collision-checked native label mapping and independent internal anchor namespace that distinguishes case reliably, even where builder slugs normalize characters. HTML and PDF link destinations must be tested, including heading links, ToC/bookmark restrictions and native label collisions.

## 7. Infrastructure, versioning and publication

Adopt the exact [sphinx-filetree infrastructure and release design](https://github.com/basejumpa/sphinx-filetree/blob/main/docs/03-software-design.md#71-project-infrastructure-and-technology), adapted to the package name and MyST-dependent semantics. Use Python, Sphinx, MyST, RapidFuzz, Git, MIT license, uv as single environment/dependency/package workflow, committed uv.lock, pytest, GitHub Actions. Linux and Windows initial acceptance targets; dependency matrix established by experiments. Actual PDF compilation in at least one CI environment with TinyTeX or equivalent. Installed users need neither uv nor a PDF toolchain for ordinary package use.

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

Bootstrap docs with MyST and filetree. Obtain sphinx-filetree from PyPI when available; if it is not available on PyPI at the time, use its [Git repository](https://github.com/basejumpa/sphinx-filetree) as a direct documentation/development dependency, pinned to a specific Git commit and recorded in uv.lock. This is not a production runtime dependency of sphinx-tracey. Native toctree fallback is permitted only for an interim preview when filetree cannot be obtained; it does not satisfy the dogfooding or release gate. Enable Tracey capabilities progressively only once implemented; final release candidate must build its own docs under strict HTML and actual PDF with both extensions. Documentation artifacts exercise row/heading scopes and test coverage; examples remain literal. This is supplementary integration evidence, not independent exhaustive verification.

## 8. Explicit risks and technical gates

| ID | Risk | Mitigation / gate |
|---|---|---|
| ^RSK-001 | Nonstandard caret parsing damages native syntax, link boundaries or offsets. | EXP-01, EXP-02; protected contexts, grammar fixtures and round-trip byte checks. |
| ^RSK-002 | Nested directives, rows, includes and virtual indexes are assigned wrong scope. | EXP-02, EXP-08; reject unsupported ambiguous cases. |
| ^RSK-003 | Native labels normalize case or PDF links target wrong anchors. | EXP-03; collision-checked mapping, verify actual destinations. |
| ^RSK-004 | Source editing races, unsafe symlinks, unsaved buffer overwritten or rebuild loop. | EXP-04; snapshot checks, explicit operations, per-file atomic writes and lock; disclose buffer limitation. |
| ^RSK-005 | Dirty cache/parallel state hides missing references or stale outputs. | EXP-05; clean-equivalence regressions. |
| ^RSK-006 | Inventory publishes conflicting, stale or incomplete data; offline builds misleading. | EXP-06; atomic Git commits, provenance, no force, cache warnings; strict release. |
| ^RSK-007 | Similarity warnings flood engineering text or miss significant case/typo issues. | EXP-07; precision-first corpus/benchmark, no semantic fuzzy matches. |
| ^RSK-008 | Independent branch allocations collide when merged. | Diagnose duplicate slots; manual resolution, no automatic completed ID change. |
| ^RSK-009 | External project key collision, detached HEAD or unsafe path encoding. | EXP-06; provenance, safe encoding and no publication when ambiguous. |
| ^RSK-010 | Filetree virtual docs or generated navigation affect trace discovery. | EXP-08; dedicated integration fixture and dogfood. |
| ^RSK-011 | Release artifact metadata or publishing identity diverges. | TST-30; strict tag and tested-artifact provenance. |
| ^RSK-012 | Historical feasibility outputs unavailable or use superseded semantics. | Preserve status honestly; re-run critical probes before commitment. |

See the [technical feasibility plan](05-feasibility/index.md) and [continuation](06-continuation.md). Implementation interfaces, supported dependency versions, exact diagnostic/Sphinx event mapping, experimental thresholds and failure-export details remain technical gates, not silently assumed product behavior.
