# Publication and maintenance evidence

## Continuous specification publication — 2026-12-30

The product owner authorized living HTML documentation and the complete PDF on GitHub Pages, with a PDF download link immediately below the HTML title. This is repository infrastructure, independent of production tagging and PyPI publication. The baseline is `0b4264ec27beef859de4661748ff54a243115e5d`. The design and test specification record the publication contract, permissions, triggers and acceptance criteria. The existing strict documentation matrix remains reusable; main-only deployment consumes its assembled site artifact. No product behavior, release scope, tag authorization or RF-019 disposition is changed. Candidate CI, integration and public URL verification remain pending until observed; record their evidence separately.

## Handbook publication navigation — 2026-12-30

The first Tracey Pages publication succeeded after the repository's Pages source was enabled ([deployment](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52713696958) for `26842be81c1a4c67f89aaaae37a683a4d3803b62`). The live HTML, 243-page PDF and canonical index returned HTTP 200 and were byte-identical to the verified site artifact. The 243 exported local item destinations were validated in the assembled site. The navigation increment updates reader-facing Handbook links to published HTML while retaining exact source and inventory evidence references and contributor pins. On 2026-12-30 the public Handbook index returned HTTP 200 and was byte-identical to the approved immutable Git snapshot (SHA-256 `826a8826872ae4b4ba119557d27b3c468d1e7c23b592016c86109a8aee4165cc`); both identify the same approved Handbook source revision and four item destinations. The default consumption input remains the pinned Git snapshot unless its approved selection policy is changed. The actual HTML/PDF link checker now covers ordinary navigation as well as native cross-item links. Candidate and deployment verification are separate gates.

## HermesBaby HTML presentation — 2026-12-30

The product owner requested consistent HTML presentation for the Handbook and this specification. Adopt the pinned Material theme, upstream table stylesheet, three-level sidebar and project-relative PDF header link, keeping the existing Tracey artwork, English labels, verified PDF and inventory configuration. The Sphinx 9 compatibility hooks preserve strict cache checking and Tracey view classes. This changes documentation infrastructure only; no runtime behavior, release scope or release authorization changes. Local serial HTML rendering passed with a test-only replacement of the theme's socket-based multiprocessing manager (unavailable in this execution environment). Normal unmodified CI remains the integration gate.

## Ideas and impulses chapter — 2026-12-30

The product owner requested a chapter for ideas and impulses within the user documentation. [Ideas and impulses](../../02-user-documentation/03-engineering-practices/01-ideas-and-impulses.md) starts with a suggestion for combining pull requests with stakeholder approval items. The chapter is informative and changes no requirement, runtime behavior or release scope. An executable test covers its documented example, including the documented limit that a changed item text does not invalidate a recorded approval. Detection of outdated approvals is an idea without a commitment. Full documentation CI remains the integration gate.

## Stakeholder baseline and AI-assisted engineering — 2026-12-30

The product owner requested the motivation and unmet needs from the article [Docs-as-Code Meets the Auditor](https://github.com/basejumpa/basejumpa.github.io/blob/ab99fb2876fe3362aa4c3d0bdb405c405985e8dc/docs/blog/2026-12-Docs-As-Code-Meets-The-Auditor/index.md), including the AI-assisted engineering perspective. The reviewed remote starting revision is `fb5df49f56e1c8e80b68d23bbecec5dff5089aed`. The new [stakeholder specification](../../03-specification/01-stakeholder-requirements.md) records 12 stakeholder roles, two operational actors, 17 needs and 25 stakeholder requirements. All 70 existing software requirements retain their identifiers and normative text; their origins are explicitly allocated in a relationship-only table. The binder-local vocabulary adds two predicates without changing the shipped defaults. Approval evidence, stakeholder validation and test execution remain distinct from declared links; prospective AI-specific integrations are not additional Release 1 scope. Tracey remains deterministic and AI-independent. No release-authority decision or production publication is changed.

Local strict Tracey model comparison with the verified remote baseline tree and the exact pinned Handbook snapshot (provided as a read-only direct input) retained the original 247 combined identities and 478 canonical edges, with no old scope-hash changes at the allocation increment; 56 new identities and 396 new canonical edges were added (67 need ownership, 89 refinements, 240 software derivations). Both models were valid with no pending definitions or diagnostics. The verification specification additionally elaborates the negative control for an unrecognized relationship phrase in the existing analysis-report scenario. The focused documentation and traceability regression reported 19 passes and one compiled-PDF scenario not selected; Markdownlint, Ruff and strict LaTeX generation passed. Strict local serial HTML rendered all four stakeholder coverage reports at 17/17, 25/25, 70/70 and 25/25; the Material theme required a test-only in-process replacement of its socket-based multiprocessing manager in this environment. Actual unmodified CI HTML and compiled TinyTeX PDF remain mandatory integration gates; local system TeX lacks a compiled format. No runtime source or dependency changes were made.

## Three-panel authoring paradigm illustration — 2026-12-30

The product owner requested the exact three-panel visual from the original stakeholder discussion. Chapter 07 now contains the additional editorial illustration `authoring-paradigms.drawio.svg`: model-centric cards, a relationship-centric item graph, and document-centric prose with a teal card outline. The existing article illustrations remain. The SVG incorporates native editable Draw.io text, rectangle and line cells, not a flattened raster image. Local rendering was visually inspected, Markdownlint passed, and strict Tracey extraction preserved all 303 combined identities and exact scope digests, all 874 canonical relationships, zero diagnostics and zero pending identifiers. No product behavior or release scope is changed. Applicable CI remains the integration gate.

## Natural document structure in the binder — 2026-12-30

The product owner asked to bring the refined article argument into the binder: directives create a second world beside the document, while Tracey makes the natural document structure traceable from the start or later. The [stakeholder motivation](../../03-specification/01-stakeholder-requirements.md), the [extension comparison](../../01-overview/06-solution-comparison.md), the [user guide](../../02-user-documentation/01-user-guide/index.md) and [ideas and impulses](../../02-user-documentation/03-engineering-practices/01-ideas-and-impulses.md) contain the respective aspects and three further editable illustrations. An executable test covers the user guide example, including the unchanged text. No need, stakeholder requirement, software requirement, runtime behavior or release scope is changed. A separate stakeholder requirement for adding traceability at a later stage is a proposal awaiting a product-owner decision. Applicable CI remains the integration gate.

(release-readiness-reassessment-2026-12-30)=

## Release-readiness reassessment — 2026-12-30

Initial Assessment on resuming the G4 work. Assessed baseline: Tracey `19723d4f5de873651dfe58eb4cc2ccc1e34b6bb1`, Handbook `995d9841f640bc624942394b8dd21ac568421fd1`. The handover revision `0b4264ec27beef859de4661748ff54a243115e5d` is superseded by ten documentation and publication merges. They leave `src/` unchanged and add one development-only dependency (`sphinx-material`); the runtime dependency declarations are unchanged.

**Integration evidence.** The entries above for 2026-12-30 describe their CI and deployment gates as pending. The following post-integration runs all completed successfully, as did the triggered Markdown and Python lint runs. Path filters did not select the implementation workflow for two merges.

| Merge   | Implementation                                                                      | Documentation Pages                                                                 |
| :------ | :---------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------- |
| 26842be | [52713696943](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52713696943) | [52713696958](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52713696958) |
| 16366cf | [52718984684](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52718984684) | [52718984612](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52718984612) |
| 7d5b588 | [52734497637](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52734497637) | [52734497592](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52734497592) |
| acb01f7 | Not triggered                                                                       | [52735789670](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52735789670) |
| d81a804 | Not triggered                                                                       | [52737846017](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52737846017) |
| 9b3134f | [52739035470](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52739035470) | [52739035399](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52739035399) |
| fb5df49 | [52742251478](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52742251478) | [52742251476](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52742251476) |
| 914b78f | [52748314666](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52748314666) | [52748312840](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52748312840) |
| 7c625da | [52753726818](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52753726818) | [52753726832](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52753726832) |
| 19723d4 | [52791211095](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52791211095) | [52791211123](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52791211123) |

The implementation run on `19723d4` includes the Linux and Windows suites, complementary execution, all six installed-distribution combinations, the newer dependency stack, the reference performance gate and the release dry run. This reassessment used the job results reported by GitHub. The contents of the run artifacts and the public website could not be retrieved from the assessment environment, so no new counts, ratios or artifact digests are recorded.

**External authority.** The read-only preflight still fails with missing creation, update and deletion rules for release tags. The only ruleset is 30694371 for the default branch, without bypass actors. No tag or GitHub release exists, and the public PyPI endpoint returns 404. The available repository connection reports administrator permission and shows bypass actors, but its access policy rejects ruleset changes and any access to deployment environments. An attempt to create the immutable-tag ruleset was rejected with HTTP 403 and changed nothing. The `pypi` environment and the pending publisher were not observable. An administrator must configure them as specified in the design, and the product owner must designate the release authorities.

**Dependency security.** On 2026-12-30 the PyPI advisory data still lists both Docutils advisories for 0.22.4 and none for 0.23.2. Sphinx 9.2.0 is still the latest release and requires Python 3.13 or later. MyST 5.2.1 is available but not verified here. The recorded risk disposition and the lock remain unchanged.

**Handbook compatibility.** The Handbook published newer snapshots. The four shared identities are unchanged, but three scope digests differ from the pinned snapshot because of table alignment markers and an added dogfooding illustration. The normative text is unchanged. The earlier statement that the public index is byte-identical to the pin applies to its observation time only. Retain the immutable pins; adopting a newer snapshot is a separate decision.

**Branches.** Neither repository has an open pull request. In addition to the two recorded historical branches, `docs/ecosystem-affiliation` contains one unmerged commit, `9ca7300`. Its documentation, implementation and Markdown lint checks failed; the commit replaced the end of the software design, including a risk list and an architectural decision, with text from this ledger. The corrected `docs/ecosystem-affiliation-verified` was integrated instead. Do not merge the failed branch; no branch was deleted.

**Record verification.** Strict local trace extraction of this record preserves all 303 combined identities and 874 canonical relationships of `19723d4`, without diagnostics or pending identifiers. Only the scopes of the two rechecked findings changed. Applicable CI remains the integration gate.

**Disposition.** WP-18 stays open on its external prerequisites only, and G4 is not accepted. WP-19 remains unauthorized.

## Footnote syntax coexistence — 2026-12-30

The product owner approved four changes after a review of caret definitions beside MyST footnotes: explicit regression fixtures, a warning for a definition directly after a footnote reference, a user guide section on footnotes and an explicit compatibility statement in REQ-023. [RF-022](../07-review-findings.md) records the corrected silent loss. Existing valid definitions, footnotes and rendered output are unchanged; the only new behavior is the `misplaced_anchor` warning, which also blocks allocation. Release scope and release authorization are unchanged. Applicable CI remains the integration gate.

**Integration evidence.** Merge [caa6266](https://github.com/hermesbaby/sphinx-tracey/commit/caa62661760f90dd3fca22f2396030789b60689a) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52800416353), [Documentation Pages](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52800416379), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52800416250) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52800416333). RF-022 is closed.

**Source baseline for G4.** The release-readiness reassessment above assessed `19723d4` and states that `src/` is unchanged since the handover revision. This no longer applies: `caa6266` changes `src/sphinx_tracey/parser.py` and `src/sphinx_tracey/collector.py`. Use `caa62661760f90dd3fca22f2396030789b60689a` as the source baseline for the remaining G4 work. Its implementation run includes the Linux and Windows suites, complementary execution, all six installed-distribution combinations, the newer dependency stack, the reference performance gate and the release dry run. The dependency declarations and the lock are unchanged. The external authority controls, the advisory data and the Handbook snapshots were not rechecked for this update; the reassessment remains their latest record. WP-18 stays open on its external prerequisites, G4 is not accepted and WP-19 remains unauthorized.

## Local icon extension specification — 2026-12-30

The product owner selected explicit Lucide named roles rather than Unicode mappings, with a locally maintained Sphinx extension under `docs/_extensions/sphinx_icons/`. Its minimal component specification lives in `docs/_extensions/sphinx_icons/docs/`. The provider is a pinned upstream distribution outside the extension source, and used SVGs must be copied into generated publications or embedded as vectors in the PDF so that reading is independent of network access. The component binder is separate from the parent publication and Tracey release traceability baseline. Implementation, version selection, feasibility evidence, strict HTML/PDF verification and dogfooding remain open; the proposed larger binder reorganization follows separately. No new Tracey runtime requirement, G4 disposition or publication authorization is introduced.

## Documentation architecture refactoring — 2026-12-30

The product owner approved the six-part reader-oriented structure. The candidate relocates active chapters, separates current status from dated evidence, and divides the user guide, reference and software design at authored heading boundaries. Historical probe listings and the separate icon component binder remain in place. The original source baseline is [5b6ee97](https://github.com/hermesbaby/sphinx-tracey/commit/5b6ee9790f7b844464a138c17299cc4700caa569).

The initial source check retains the same 220 identifiers in the release coverage families; local Markdown link and directive targets resolve in the candidate tree. These observations do not establish semantic equivalence or successful rendering. The branch CI requires a separately built baseline traceability model and compares item identities and containment, relationships, authored occurrences and ownership, and diagnostics with the candidate. Strict HTML and compiled PDF, executable examples, provenance, coverage and existing quality gates remain mandatory. Review published legacy page routes and preserve or explicitly disposition them before integration. No runtime, acceptance criteria, release authorization or third-party dependency is changed by this increment.

The first candidate exposed misaligned Markdown table columns after link length changes, outdated vocabulary download paths, and an unresolved current-status section anchor. Corrective work realigns only the affected tables, updates both download and literalinclude verification paths and adds an explicit section label. The HTML build now also generates offline legacy page routes from an explicit migration map and actual rendered target anchors; redirect targets and the original theme checks are verified separately. Full candidate verification remains pending.

**Integration evidence.** The candidate `6ef0a60` passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52841133920), [documentation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52841133941) and both lint workflows; the documentation run includes the comparison with the original semantic model. Merge [4a90b27](https://github.com/hermesbaby/sphinx-tracey/commit/4a90b27) has the same tree and passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52843620173), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52843620114) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52843620185). Its first [Documentation Pages run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52843620027) built and assembled the site, but the deployment failed: the deployment action did not find the uploaded artifact, and the retried job then found two artifacts with the same name. A [new run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52845923089) on the same revision built and deployed the site successfully. Recover from this failure with a new run, not by retrying the failed job.

(release-control-evidence-2026-12-30)=

## Release-control evidence — 2026-12-30

The product owner configured the external release controls on GitHub and PyPI. This record supersedes the external-authority observations in the reassessment above.

| Control                  | Observed setting                                                                                                        | Evidence                                        | Result        |
| :----------------------- | :---------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------- | :-----------: |
| `release-tags-creation`  | Ruleset 30920242, active, `refs/tags/v*`, no exclusions, creation restricted; only bypass actor is the user `basejumpa` | Authenticated repository API                    | Confirmed     |
| `release-tags-immutable` | Ruleset 30920332, active, `refs/tags/v*`, no exclusions, updates and deletions restricted; no bypass actors             | Authenticated repository API                    | Confirmed     |
| PyPI pending publisher   | Project `sphinx-tracey`, repository `hermesbaby/sphinx-tracey`, workflow `release.yml`, environment `pypi`              | Product owner's screenshot of the PyPI settings | Confirmed     |
| `pypi` environment       | Not observed                                                                                                            | None                                            | Not confirmed |

The first version of the creation ruleset was disabled and targeted `*v`. The recheck found this, and the product owner corrected it. The product owner's account is the only designated release authority.

The preflight now accepts the tag rules. It cannot complete in the assessment environment, whose access policy rejects requests for deployment environments. The following evidence is still required:

- complete preflight output from an environment with access to the public API
- administrator view of the `pypi` environment with the required reviewer, disabled administrator bypass and `v*` as the only deployment policy, of type tag

No release tag, GitHub release or PyPI upload exists. A pending publisher does not reserve the project name. WP-18 and G4 remain open, and WP-19 remains unauthorized.

## Product overview for new readers — 2026-12-30

The product owner reported three defects of the product overview: the comparison with the two other extensions took too much space at the beginning, implemented Tracey features were still labeled as targets, and the text did not make readers curious about document-first authoring. The [product overview](../../01-overview/index.md) now opens with one complete example, the benefits for writers and readers, a live coverage report and the capabilities. The [comparison](../../01-overview/06-solution-comparison.md) is condensed and follows as the last chapter of the part; its former page address remains a legacy route.

The capability entries for Tracey were reconciled with the implementation and its automated tests on the baseline `6bde0da`. Implemented capabilities, including numeric coverage thresholds and multi-hop coverage, are marked as available. Typed item fields, schemas, test results, calculated fields and generated relationship graphs are explicitly marked as not provided. The entries for the other extensions are unchanged and were not reviewed again. The chapters keep the statement that the first production release is not accepted.

An executable test covers the overview example, including the documented diagnostics. No requirement, runtime behavior, release scope or release authorization is changed. Applicable CI remains the integration gate.

(g4-acceptance-2026-12-31)=

## G4 acceptance — 2026-12-31

The product owner closed RF-019, WP-18 and G4 and authorized the first production release on 2026-12-30. This record supersedes the outstanding items in the release-control evidence above.

**External controls.** The tag rulesets and the pending publisher are unchanged since that record. The manual [Release Controls run](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52856591769) on `fff1f8d` completed the public preflight: the tag rules, the required reviewer and `v*` as the only deployment policy of type tag are present. The product owner checked the remaining private settings as administrator, namely the identity of the reviewer and the disabled administrator bypass, and confirmed them by statement. No screenshot of these two settings exists.

**Integrated revision.** The reviewed revision [9761555](https://github.com/hermesbaby/sphinx-tracey/commit/9761555) passed [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52856894406), [Documentation Pages](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52856894425), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52856894418) and [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52856894453). The implementation run includes the Linux and Windows suites, complementary execution, all six installed-distribution combinations, the newer dependency stack, the reference performance gate and the release dry run. The product source is unchanged since the baseline `caa6266`.

**Tagged-build simulation.** Ordinary CI does not run the documentation and integration tests on a tag. They were therefore exercised in a disposable local clone with a synthetic tag and the environment variables of a tag workflow. Strict trace extraction, provenance and TIF checks passed; 1,074 integration and unit tests passed with one renderer omission, and the packaging test passed. The release bundle produced both distributions with the exact version, and the integrity check passed. Actual HTML and PDF rendering were not part of this simulation. The clone was never pushed.

**Residual risks.** RF-020 stays a documented residual risk: the locked Docutils 0.22.4 has two known advisories, and native builds remain restricted to trusted sources. A pending publisher does not reserve the project name until the first upload.

| Item    | Disposition                                                                                          |
| :------ | :--------------------------------------------------------------------------------------------------- |
| RF-019  | Closed                                                                                               |
| OD-10   | Decided: publisher, protected tags and full CI are in place; the release smoke test follows in WP-19 |
| RSK-011 | Mitigated by the verified controls; recheck with the published distributions in WP-19                |
| WP-18   | Accepted                                                                                             |
| G4      | Passed                                                                                               |
| WP-19   | Authorized                                                                                           |

**Release documentation.** The README becomes the description on PyPI. Its links and logo now use absolute addresses, because relative targets do not work there.

## Comparison without selection guide — 2026-12-31

The product owner rejected the selection guide in the [extension comparison](../../01-overview/06-solution-comparison.md). The guide, its scenario table and the pilot recommendation are removed. The comparison now describes the particular strengths of each extension instead of recommending one, and its title and summary are adjusted accordingly. No capability entry, requirement, runtime behavior or release scope is changed. Applicable CI remains the integration gate.

## Build on Python 3.14 — 2026-12-31

The product owner decided before the first release to move the project's own build to Python 3.14 and to keep the support and the tests for Python 3.12. The build, documentation, performance and release jobs now use Python 3.14 with Sphinx 9.2.0 and Docutils 0.23.2. The complete test suite now runs on Python 3.12, 3.13 and 3.14, each on Linux and Windows; before, it ran on Python 3.12 only. The former job for the newer dependency stack ran a part of this suite on Python 3.13 and is replaced by the complete run on the same dependency versions. Runtime source, dependency ranges and acceptance limits are unchanged.

The new build-environment tests failed before the change and pass afterwards. Local runs without PDF scenarios passed on Python 3.14.6 and 3.12.3 with 1,082 tests each and one renderer omission. The advisory data for all 39 runtime packages of the newer stack listed no known vulnerability on 2026-12-31. This is a dated database result, not proof of absence. RF-020 records the remaining risk on Python 3.12.

The G4 acceptance above refers to the earlier build environment. Release the revision that contains this change only after its own post-integration CI has passed, including HTML, PDF and the reference performance gate. Earlier performance measurements used Python 3.12 and are not directly comparable.

(first-production-release-2026-12-31)=

## First production release — 2026-12-31

The product owner created the tag and the [GitHub release](https://github.com/hermesbaby/sphinx-tracey/releases/tag/v2026.12.31.1) `v2026.12.31.1` on `cdbd68ab34c3eb61a38d1e35b942d44016689a93` and approved the deployment to PyPI.

**Released revision.** `cdbd68a` contains the Python 3.14 build and passed [Documentation Pages](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52867935958), [Python lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52867936037), [Markdown lint](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52867936007) and [implementation](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52867935987) before the tag was created. In the first implementation attempt, the installation of native tools on Ubuntu with Python 3.12 did not finish within 28 minutes. The run was cancelled before any test of that job started, and only the unfinished jobs were run again on the same revision. The second attempt passed.

**Release run.** [Run 52873448862](https://github.com/hermesbaby/sphinx-tracey/actions/runs/52873448862) passed on the first attempt: 25 jobs succeeded, and the two jobs that do not apply to a tag were skipped. It validated the tag, ran the complete tests and both documentation builds, built the distributions on Python 3.14.11 and checked the live protections again before the upload. The upload used Trusted Publishing without an API token.

SHA-256 of the wheel `sphinx_tracey-2026.12.31.1-py3-none-any.whl`:

~~~text
9c9c974d48b7cdc87dc4f65e030e286d566db9b6d14c9df3c675b0c854e3ca94
~~~

SHA-256 of the source distribution `sphinx_tracey-2026.12.31.1.tar.gz`:

~~~text
4ab744530e0e68e919dc1215dd741efb5c080c9d2f5356454afe828a771992d4
~~~

**Verification of the publication.** Both files were downloaded from PyPI and are identical to the files that the release run tested. The wheel and the source distribution were each installed from PyPI on Linux with Python 3.12, 3.13 and 3.14. In all six environments, allocation assigned the expected number, the strict HTML build produced the expected link and the index passed validation. Python 3.13 and 3.14 received Docutils 0.23.2, Python 3.12 received Docutils 0.22.4 as described in RF-020.

**Disposition.** The release smoke test for OD-10 passed. The published metadata, the tag and the tested files agree, as RSK-011 requires. The maintenance phase begins with the pull request that contains this record. The repository protections for the pull-request workflow are still to be configured by an administrator; WP-19 remains open until then.

**Limitation.** The rendered HTML and PDF of the release run exist only as CI artifacts, which GitHub deletes after its retention period. They were not archived separately.

**PDF check of this record.** The first version of this record failed the strict PDF check: a listing in the user guide exceeded the page height by 0.62 pt after a text change, and a checksum table exceeded the page width. The checksums are now listings, and the user guide keeps the independently corrected version from `fb37193` on the default branch, which shows the tutorial in two steps. The check and the listing layout are unchanged. A local experiment with five padding values shows that the height problem depends on the position of the page break and can return after unrelated changes. A layout correction for listings that continue on the next page remains open.

## Short name and slogan — 2026-12-31

The product owner decided that the short name of the tool is Tracey, pronounced like the first name. “Sphinx, trace why!” is the slogan and no longer the pronunciation. The README and the documentation landing page are adjusted accordingly. The PDF cover already shows the sentence as the slogan and is unchanged. The package, repository and command remain `sphinx-tracey`.

## Necessary CI checks — 2026-12-31

The product owner asked whether every CI check is necessary for every change. Pull request 3, which contains the release record, was integrated by merge `1ece8ac` before this increment.

**Measurement.** Between 2026-12-30 and the morning of 2026-12-31 the implementation workflow ran 56 times. In 29 runs only documentation had changed, and in 11 further runs only documentation and tests. One run used 59 to 65 runner minutes; the tests on Windows took more than half of them and the reference performance 7 to 8.5 minutes. Each state of a pull request was checked twice, by the push and by the pull request, and once more after the integration. A change of one sentence therefore used about 190 runner minutes.

**Findings and decisions.**

- The second run for each pull request state added no information. Branch pushes no longer start checks.
- A documentation change cannot affect Windows, older Python versions, the installed package or the performance. It now runs the complete tests once, on Linux with the primary Python version, because many tests read the documentation.
- The performance measurement now runs only if package source, dependencies or the measurement itself change.
- For changes to source, tests, tools or dependencies, the full matrix with all three Python versions on both platforms is unchanged. The release workflow is unchanged and always complete.
- The comparison with the old binder structure applied to one former branch only. The step and its tool are removed.

**Reliability.** Every job has a time limit. The installation of Ubuntu packages is stopped after a limit and repeated up to three times; a simulation with stand-in commands covers success, one blocked attempt and permanent failure. The first run of this change used a limit of 150 seconds and failed: the package server delivered about 200 kB/s, too slow for 122 MB. The limit is now six minutes for each attempt, and stalled connections are dropped after 20 seconds. All GitHub actions now use versions on Node.js 24.

The expected use for a documentation change is below 10 runner minutes for each run. Confirm this with the first documentation-only pull request.

## Parallel tests and representative matrix — 2026-12-31

The product owner asked how to make the CI faster and whether every change needs all combinations of Python version and platform. This increment is based on the necessary CI checks above and changes two of its decisions: the full matrix and the performance measurement no longer run for every change of source or tests.

**Measurement.** The last 100 runs until the morning of 2026-12-31 used about 1,670 runner minutes. The tests on Windows used 48 % of them, with 11 to 13 minutes for each job, almost only for the tests themselves. The installation of the native tools and TinyTeX needs 35 to 40 seconds for each Linux test job. A complete run has 28 jobs and used 71 runner minutes.

**Findings and decisions.**

- The suite used one processor only. It now runs in parallel with `pytest-xdist`. A local comparison with two processors needed 91 instead of 155 seconds, and all 1,091 tests had the same result. Seven PDF tests failed in both runs because the local LaTeX installation is incomplete; CI verifies them.
- Changes now run on Linux with Python 3.12 and 3.14 and on Windows with Python 3.14. Python 3.13 uses the same locked dependency stack as Python 3.14. In 28 unsuccessful implementation runs, Windows failed alone twice; no Python version failed alone, but the three versions had been tested for less than a day.
- The full matrix runs every night, for each release and for changes of dependencies or of the implementation workflow.
- The reference performance is measured after the integration, every night and for each release. A pull request no longer waits for it.
- A container image with the native tools is not introduced. It could save only a part of the 40 seconds, does not help on Windows and needs its own maintenance.

**Remaining risk.** A defect that appears only in an omitted combination, or a performance regression, can reach main and is found there. The release gate is unchanged and rejects both.

## Page breaks of PDF listings — 2026-12-31

This increment removes the height problem that the release record describes. The debug output of framed.sty 0.96 shows the cause: the package splits a listing without the depth of its last line, but includes this depth in the size of the frame. Depending on the position on the page, the frame becomes up to 3.6 pt too high. The earlier changes of padding and text only moved the page breaks.

The correction includes the depth in the split. In a local experiment with 750 combinations of listing length and position, the uncorrected package exceeded the page height in 127 places and the corrected package in none, with five padding values. In the complete binder, the padding values 1 pt and 1.5 pt caused three overflows each before the correction and none afterwards. The strict page check and the listing padding are unchanged. The new compiled test failed before the correction and passes afterwards; its negative control confirms that it detects the original defect.

(optional-colon-in-relationship-declarations-2026-12-31)=

## Optional colon in relationship declarations — 2026-12-31

The product owner requested that `Verifies: REQ-001` declares the same relationship as `Verifies REQ-001`. Until now, the form with a colon resolved only as a generic reference, without a diagnostic. The baseline is `4322b68`.

**Change.** The declaration grammar accepts one optional colon between the predicate and its targets (REQ-016, REQ-018, REQ-019, REQ-052). The requirements, the detailed design, the scenarios TST-15, TST-16 and TST-40, the user guide and the vocabulary reference describe the rule. The vocabulary, its schema, the exported format and the directives are unchanged.

**Effect on existing documents.** Text such as `See: REQ-001` now creates a typed relationship instead of a generic reference. Views, exports and coverage results can therefore change. Outside an identified scope, such a line now reports `missing_subject`, which fails a build that treats warnings as errors. A project that configured a phrase with a colon as a workaround keeps its meaning.

**Evidence.** Before the implementation, 35 of the first 55 new test cases failed, and the 20 negative and regression controls among them passed. With the implementation and one additional header control, the complete local suite passed: 1147 tests with Python 3.14 on Linux, none skipped and no expected failures. Ruff and Markdown lint passed. The binder contains the same 300 items and 879 canonical relationships with and without the changed grammar. The strict HTML and PDF builds with Filetree passed, and the PDF link and layout checks reported no problems.

**Limitation.** The local PDF was built with TeX Live 2023 and PlantUML 1.2020.02 from Ubuntu packages, not with the pinned TinyTeX distribution. The CI checks with the pinned tools, on Windows and with Python 3.12 and 3.13, remain open until the pull request runs.
