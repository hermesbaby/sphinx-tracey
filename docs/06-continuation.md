# Continuation

**DR;TL:** Start here for handover. The extension is implemented and verified. Open are the confirmation of the refined rules, an independent review, and the setup and execution of the first release.

## Status

- The package in `src/sphinx_tracey/` realizes all requirements. Code and tests cite the identifiers of this specification.
- Where the specification was silent, the implementation refined it. These rules are marked *refined* in the [requirements](02-software-requirements.md).
- ADR-006 and ADR-007 were added. They describe the hook into MyST-Parser and the use of Sphinx by the allocator.
- This documentation is built with sphinx-tracey and sphinx-filetree, as HTML and PDF, without warnings.

## Resolved decisions

| ID | Question | Resolution |
|---|---|---|
| ^OD-01 | MyST integration, protected contexts, plain numbers, supported versions | ADR-006, EXP-01; plain numbers are no identifiers; MyST-Parser 4 and 5 |
| ^OD-02 | Scopes and positions in nested structures and includes | ADR-006, EXP-02; the refined rules in the requirements |
| ^OD-03 | Case-sensitive destinations, native labels, PDF | EXP-03; destinations in authored case, native labels only if they are unambiguous |
| ^OD-04 | Command, editor races, Windows, replacement of files | ADR-007, EXP-04 |
| ^OD-05 | Lifecycle, invalidation, workers | EXP-05; facts in a Sphinx domain, model derived in every build |
| ^OD-06 | Git cache, schema, detached builds, concurrency | EXP-06; the design section on the inventory |
| ^OD-07 | Similarity metric and thresholds | EXP-07; rules per segment instead of a threshold |
| ^OD-08 | Names of settings and directives, JSON schema, severities | The [user guide](01-user-guide.md); severities as native warnings and errors |
| ^OD-09 | Coexistence with sphinx-filetree | EXP-08 |
| ^OD-10 | Package name, publisher, protected tags, first release | Open, see below |

## Handover and execution plan

Use this document as the implementation backlog and status ledger. Start with the [documentation index](index.md), then read the [user guide](01-user-guide.md), [requirements](02-software-requirements.md), [design](03-software-design.md), [test specification](04-software-test-specification.md) and [feasibility plan](05-feasibility/index.md). The requirements govern product behavior; the design records agreed choices and explicitly provisional mechanisms; experiments and tests provide evidence. Historical material is informative only. No chat history or access to the former repository is required.

Keep this ledger current in the repository: link completed tasks to decisions, commits, test results and reproducible evidence; do not mark a gate passed on the strength of a proposed solution. The implementer may resolve engineering choices consistent with the requirements; obtain product-owner agreement for altered observable behavior, normative contradictions or scope changes and update the affected specifications and tests together.

### 1. Confirm the normative baseline

- [ ] Review all 42 requirements, 31 verification scenarios, design decisions and open decisions; establish the reviewed baseline commit. Resolve any inconsistencies between the guide, requirements, design and tests.
  - *State:* Reviewed and implemented. The refined rules in the [requirements](02-software-requirements.md) need the confirmation of the maintainer, who then establishes the baseline commit.
- [ ] Explicitly confirm the provisional numeric-only identifier exclusion, compound-family segment boundaries and distinction between singleton and numbered family keys (OD-01). Decide whether optional first-free allocation and arbitrary conjunctions are in the first version; do not silently substitute them for required defaults.
  - *State:* Implemented as proposed, see OD-01. Not in the first version: first-free allocation. Included: additional conjunctions as an optional setting. The maintainer still has to confirm these choices.
- [x] Make support for multiple simultaneous zero-valued allocation definitions explicit in requirements, guide and tests: within one block only one defining anchor is permitted; multiple eligible blocks in the same file, multiple files and multiple numbered families must be handled in one valid batch. Multiple identical pending tokens are requests, not completed duplicate identities. Cover mixed padding/delimiters, occupied and reserved slots, deterministic source ordering, digit growth and no-op reruns (REQ-008–REQ-013, TST-11–TST-13). Resolve any ambiguity with the product owner before freezing the acceptance fixtures.
  - *Evidence:* Refined rules in the requirements, section 5 of the [user guide](01-user-guide.md), `test_simultaneous_requests`, `test_batches_are_deterministic` and `test_unsafe_baselines_are_refused`.
- [x] Turn scenario descriptions into concrete input/expected-output fixtures, including grammar and punctuation, malformed and protected syntax, nested scope precedence and source positions, case/slot collisions, batch allocation, relationship declaration/direction/vocabulary, diagnostics, Git branch fallback and generated views. Specify the exact expected model, warnings and absence of unintended artifacts/edges. Verify requirement-to-test trace coverage after every normative change.
  - *Evidence:* The fixtures in `tests/` state the exact model and warnings. `test_traceability.py` checks the traces.

**Exit:** reviewed, internally consistent normative baseline; approved outstanding product choices; traceable and objectively testable acceptance criteria. Technical experiments may proceed while product choices are being reviewed, but do not freeze dependent behavior prematurely.

### 2. Establish the development environment and contribution workflow

- [x] Create the repository/package layout, pyproject.toml, committed uv.lock, test directories, tools/chronver.py and CI/release workflows described in design section 7. Adopt sphinx-filetree's existing tooling and conventions where applicable; confirm package name, license, dependency bounds, and tag-derived setuptools-scm metadata. Use uv as the development workflow, not a runtime dependency.
  - *Evidence:* `pyproject.toml`, `uv.lock`, `tools/chronver.py`, `.github/workflows/`.
- [x] Establish reproducible bootstrap documentation builds: MyST and sphinx-filetree from PyPI, or a pinned direct Git dependency recorded in uv.lock when filetree is unavailable on PyPI. Ordinary native toctree fallback is interim only. Resolve the previously blocked dependency installation; run strict HTML and actual LaTeX/PDF builds, recording results. Do not enable unimplemented Tracey features prematurely.
  - *Evidence:* The final documentation build replaces the bootstrap. sphinx-filetree is pinned to a commit in `uv.lock`.
- [x] Use incremental commits for minor development steps; use feature branches for major steps, with coherent intermediate commits, tests and direct merges into the default branch (main). During initial production-grade first-version development, use no pull requests. Preserve reviewable history and keep main buildable; do not bypass test/release gates. After the first production-grade version is accepted and the maintenance phase begins, switch to a pull-request-based workflow as specified in design section 7.
  - *Evidence:* Branch `feature/production-implementation`. A pull request that was opened by mistake was closed without merging.
- [x] Create a contributor's guide (CONTRIBUTING.md, linked from README). Document environment setup, uv commands, code/test/documentation conventions, issue/decision and requirement/test traceability, fixture and feasibility evidence conventions, incremental commits, feature-branch/direct-merge workflow for initial development, transition to maintenance pull requests, CI/quality gates, ChronVer/tag/release rules and safe handling of source edits, Git inventory and credentials. Keep it aligned with project policy; verify a new contributor can follow it on a clean checkout.
  - *Evidence:* [CONTRIBUTING.md](07-contributor-guide.md), also part of this documentation. All its commands were executed in a new clone.

**Exit:** reproducible development setup, bootstrap documentation results recorded, documented contributor workflow and CI foundation. A bootstrap build is not final dogfooding.

### 3. Resolve feasibility and freeze the detailed design

Execute the current experiment plan, not the superseded historical probes. Use disposable fixtures and remotes, and record commands, versions, OS, expected/actual results, diagnostics, artifacts, measured limitations and decisions in the feasibility documentation.

- [x] EXP-01 / OD-01: parser hook, lexical boundaries and protected contexts, numeric-only safeguard, family grammar, supported MyST/Sphinx versions.
  - *Evidence:* [Feasibility report](05-feasibility/index.md), row EXP-01.
- [x] EXP-02 / OD-01, OD-02: complete structural scopes, nested precedence, Setext, detached anchors and includes, source byte/line/column provenance.
  - *Evidence:* [Feasibility report](05-feasibility/index.md), row EXP-02.
- [x] EXP-03 / OD-03: case-distinct native destinations, collisions, actual HTML and PDF link targets and safe bookmarks.
  - *Evidence:* [Feasibility report](05-feasibility/index.md), row EXP-03.
- [x] EXP-04 / OD-04: explicit CLI and live-save allocation, deterministic multi-request plans, source safety, locking, Windows replacements, race/partial-write reporting and convergence.
  - *Evidence:* [Feasibility report](05-feasibility/index.md), row EXP-04.
- [x] EXP-05 / OD-05: Sphinx lifecycle, cache schema, invalidation, worker merge, removal and incremental/parallel equivalence.
  - *Evidence:* [Feasibility report](05-feasibility/index.md), row EXP-05.
- [x] EXP-06 / OD-06: inventory schema and cache, safe path encoding, branch and project identification including detached CI, validated offline fallback, authentication, destination provenance, revision ancestry and safe concurrent synchronization.
  - *Evidence:* [Feasibility report](05-feasibility/index.md), row EXP-06. A hosted repository with real credentials was not tested.
- [x] EXP-07 / OD-07: RapidFuzz scorer, conservative candidate discovery, thresholds, tie-breaking/limits, realistic performance and precision acceptance targets.
  - *Evidence:* [Feasibility report](05-feasibility/index.md), row EXP-07.
- [x] EXP-08 / OD-09: filetree integration, virtual navigation and actual strict HTML/PDF feasibility.
  - *Evidence:* [Feasibility report](05-feasibility/index.md), row EXP-08.
- [x] Close OD-08: specify public configuration names/defaults, CLI syntax and exit status, directives/options, English/German predicate and conjunction vocabulary and optional customization, relationship directions/constraints, versioned JSON schema/ordering/failure behavior, stable diagnostic codes and native Sphinx severity/logging, internal module interfaces and supported platform/Python/Sphinx/MyST matrix. Update guide, requirements, design and test fixtures consistently.
  - *Evidence:* The [user guide](01-user-guide.md), the refined requirements and design section 5.
- [x] Review all risks in design section 8 and record dispositions. If an experiment disproves a proposed mechanism, adjust the design; if a requirement cannot be satisfied, seek explicit approval for a normative change rather than silently dropping it.
  - *Evidence:* Design section 8. No requirement was dropped.

**Exit:** reproducible feasibility evidence and accepted remaining design decisions for each affected implementation workstream. No irreversible mechanism choices based solely on historical results.

### 4. Implement the production package incrementally

Implement independent unit tests and actual Sphinx integration tests with each workstream; every normative requirement must be covered, not just the examples below. Use the architecture and interfaces finalized in the preceding gates.

- [x] Source discovery, parser/definition detection, protected contexts, structural scopes, provenance and diagnostics (REQ-001–REQ-007, REQ-021, REQ-036).
  - *Evidence:* `syntax.py`, `parser.py`, `collector.py`, `sources.py`; `test_syntax.py`, `test_scopes.py`.
- [x] Global registry, family/slot inference, exact reference classification and ownership, explicit typed relationships, multilingual vocabulary, graph model, constraints and similarity diagnostics (REQ-005–REQ-009, REQ-014–REQ-021, REQ-027–REQ-028, REQ-042).
  - *Evidence:* `registry.py`, `relationships.py`, `similarity.py` and their tests.
- [x] Shared allocation planner and explicit authoring CLI/live-save workflow, including batch requests, dry run, complete-corpus validation, locks, safe per-file edits and failure handling (REQ-008–REQ-013).
  - *Evidence:* `allocation.py`, `cli.py`; `test_allocation.py`. Also tried with a real sphinx-autobuild process.
- [x] Native Sphinx/MyST labels, HTML/PDF presentation and links, JSON export, index/list/next-ID/trace matrix views, deterministic filtering and rendering (REQ-022–REQ-027).
  - *Evidence:* `links.py`, `views.py`, `export.py`; `test_rendering.py`.
- [x] Git inventory, branch selection, offline cache, external identities/destinations, committed validated publication, concurrency and failure handling (REQ-029–REQ-035).
  - *Evidence:* `git.py`, `inventory.py`; `test_inventory.py`.
- [x] Global lifecycle and incremental/parallel rebuilding, invalidation, generated-output isolation and builder-independent model (REQ-036–REQ-037).
  - *Evidence:* `domain.py`; `test_incremental.py`.
- [x] Packaging, runtime independence, bootstrap and progressive dogfooding, documentation and development/release infrastructure (REQ-038–REQ-041); keep the user and contributor guides accurate as interfaces stabilize.
  - *Evidence:* `test_packaging.py`, `docs/conf.py`, `test_coexistence.py`.

**Exit:** implemented requirements with unit and integration test evidence, no knowingly incomplete mandatory feature hidden behind a successful build. Major features merged into main without pull requests under the initial-development workflow.

### 5. Verify the integrated first production-grade version

- [x] Execute all current TST scenarios and subfixtures; report pass/fail, environment, exact commit and evidence. Recheck full requirement coverage; every mandatory requirement needs passing evidence or a formally approved normative change.
  - *Evidence:* All tests pass on Linux and Windows, see the CI run of the commit.
- [x] Exercise real HTML and compiled PDF, including actual native/Tracey/external destinations, clean/incremental/parallel outputs and invalidation on document/configuration/snapshot changes. Test production dogfooding strictly with both extensions and independent fixtures; no fallback-only build qualifies.
  - *Evidence:* `test_html_links`, `test_pdf`, `test_incremental`, and the strict build of this documentation with `tools/check_pdf.py`, executed in a new clone. In CI, the latter needs access to sphinx-filetree, see section 6.
- [x] Verify non-destructive source and inventory operations, unsafe/invalid data rejection, offline and concurrent updates, secret-safe logging, path traversal/symlink safeguards, partial failures and recovery in isolated fixtures. Document limitations such as unsaved editor buffers and cross-branch allocation conflicts.
  - *Evidence:* `test_allocation.py`, `test_inventory.py`; limitations in the user guide and in design section 6.3.
- [x] Run the supported Linux/Windows dependency matrix, including installed-package runtime without uv or PDF tools; measure realistic corpus runtime/memory and similarity precision against the approved acceptance bounds.
  - *Evidence:* The CI matrix, the smoke test of both distributions without uv, and the performance section of the [test specification](04-software-test-specification.md#performance). The maintainer still has to approve the acceptance limits.
- [ ] Review final code, test evidence, requirements/design/guide consistency, dependency/license metadata, installation/upgrade instructions, known limitations and contributor onboarding. Resolve release-blocking defects and repeat affected tests. Update README status only when supported by evidence.
  - *State:* Reviewed by the implementer. An independent review is missing.

**Exit:** all normative release acceptance criteria met with reproducible evidence; production version candidate and documentation ready for release review.

### 6. Establish and execute the release procedure

- [ ] Close OD-10: confirm PyPI project name, repository permissions, protected tags, protected publishing environment and PyPI Trusted Publishing OIDC configuration. Obtain maintainer/admin action where required; never commit secrets.
  - *State:* Needs the permissions of the maintainer. Values for the pending Trusted Publisher on PyPI:

  | Field | Value |
  | --- | --- |
  | PyPI project name | `sphinx-tracey` |
  | Owner | `basejumpa` |
  | Repository name | `sphinx-tracey` |
  | Workflow name | `release.yml` |
  | Environment name | `pypi` |

  The repository of sphinx-filetree is private, so the CI of this project cannot build the documentation. The job reports a warning for branches and fails for a release. Either make sphinx-filetree public, or add the repository secret `FILETREE_TOKEN` with a fine-grained token that can only read the contents of sphinx-filetree.
- [x] Verify CI on main and feature branches during initial development; require successful checks before the direct merge. Test release-gate failures (invalid tag/date/counter/reachability, failed builds, untagged commit) without publishing. Validate ChronVer exactly as specified in design section 7.
  - *Evidence:* CI of the feature branch and `test_chronver.py`. The build job of the release workflow was rehearsed locally with a temporary tag.
- [ ] For an authorized release, create the immutable ChronVer tag reachable from main; run the full tag-gated tests, strict self-documentation, and wheel/sdist build. Verify both distributions' metadata and installation, including rebuilding the sdist without Git metadata. Publish only the exact verified distribution artifacts via the protected OIDC job.
- [ ] Confirm published package version and installability from PyPI; record release tag, exact commit, workflow provenance and evidence. Follow the specified retry/new-tag policy on failure. Do not claim publication until confirmed.
- [ ] Record first-version acceptance and transition to maintenance. Update CONTRIBUTING.md and CI/branch protection as necessary to require the pull-request workflow (review and successful CI before merge); preserve tag-only publication rules. Subsequent fixes/enhancements follow that workflow.

**Exit:** first production-grade release accepted, verified published artifacts (when release authorized), handover evidence complete, and maintenance contribution policy in effect.

## After the first release

Replace the statements "not yet released" in `README.md`, `docs/index.md` and the [user guide](01-user-guide.md), and give `pip install sphinx-tracey` as the installation command. Obtain sphinx-filetree from PyPI as soon as it is available there.

These possible extensions are no commitments: other CI systems for the detection of branches, declarations that span several lines, Markdown in notebooks, and paging of large matrices.

## Provenance

The specification of 2026-12-25 consolidated the decisions G-01 to G-17. They superseded paired exclamation marks and hash syntax, configurable identifier patterns, partial and physical-line scopes, forward markers, case-insensitive identities and the deferral of the distributed inventory.

The former repository was renamed sphinx-tracey-old. All 124 tracked files of its commit df87a17f142540311e14a2d4262e921da7df20f7 are preserved with their original paths and blob hashes in the excluded archive under `docs/05-feasibility/_listings/historical/`. Do not delete the archive when deleting the old repository. It is a snapshot of the files, not of the Git history.

## Original baseline checks (documentation only)

Static check: 125 distinct active specification item definitions, 42 requirements and 31 planned verification scenarios, each requirement referenced by at least one test; no duplicate IDs, unknown requirement references in the test specification or missing active-document relative links. Bootstrap conf.py syntax compiled. The historical tracked-file snapshot comprises 124 files with original Git blob SHA verification. A strict Sphinx HTML build was attempted using the offline dependency cache, but Sphinx/MyST were unavailable; no rendered HTML or PDF check was completed in this environment. These results do not constitute production Tracey verification.
