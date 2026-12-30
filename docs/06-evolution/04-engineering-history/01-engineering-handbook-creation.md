# Engineering Handbook creation

**DR;TL:** HermesBaby will maintain a shared Engineering Handbook for the engineering of its tools and components. Tracey's specification binder is the initial source. Generalize the existing engineering material in place, preserving Tracey's full engineering precision and obligations, then extract the shared material into its own repository. Each project records its tailoring and owns its product specification and evidence. The handbook never depends on its consumers.

Status: the direction, repository name, target structure and licensing policy are agreed (2026-12-28). WP-20 federation, WP-21 preparation, WP-22 extraction, WP-23 namespace and WP-24 published indexes and direct inputs are integrated. The independent Handbook is published. This chapter preserves the transition plan and decisions; the standalone Handbook is the common engineering authority.

## Purpose and scope

The [HermesBaby Engineering Handbook](https://hermesbaby.github.io/engineering-handbook/) will be the common source of engineering philosophy, methods, applicable reference standards, conventions, technology guidance and repeatable procedures across the HermesBaby ecosystem. The independent repository now contains the reviewed and published Handbook.

The aim is one maintained body of engineering knowledge, not a separate methodology for each tool. The default assumption is that an engineering principle or method useful for Tracey is worth assessing for general applicability. Where an activity or technology does not add value in a particular context, tailor its application rather than inventing a different engineering philosophy. Common applicability does not mean that every technique is mandatory for every component.

Distinguish three layers: shared engineering guidance; project-specific tailoring and evidence; and product-specific requirements, design and verification. The tool's own philosophy as a domain-independent traceability extension, as described in the [binder index](../../index.md), is product strategy, not an engineering process to impose on other tools. Similarly, product risks, architecture, interface semantics and acceptance criteria remain product-owned. Tracey continues to impose no engineering methodology on its users.

```{figure} ../../_figures/handbook-layers.svg
:alt: Shared handbook principles and practices inform project tailoring, which determines applicable obligations for the product specification and evidence.

One shared engineering baseline, explicit project tailoring and independent product specifications.
```

## Name and terminology

| Candidate             | Rationale and disposition                                                                                   |
| :-------------------- | :---------------------------------------------------------------------------------------------------------- |
| engineering           | Broad, but describes a field or organization rather than the nature of the repository. Not selected.        |
| engineering-handbook  | Selected: a durable reference covering why, what, how, standards, methods and practical procedures.         |
| engineering-playbook  | Strong for repeatable actions and response patterns, but too narrow for the entire reference. Not selected. |
| engineering-guide     | Accessible, but can suggest primarily advisory or introductory material rather than a maintained baseline.  |
| engineering-practices | Appropriate for shared ways of working, but less clearly encompasses standards, rationale and governance.   |
| engineering-manual    | Suitable for formal procedures; less natural for an evolving collaborative knowledge base.                  |

Comparable public approaches include [GitLab's Handbook, Engineering section](https://handbook.gitlab.com/handbook/engineering/) and [Google Engineering Practices Documentation](https://google.github.io/eng-practices/). These illustrate handbook and practices terminology; neither is a template or a claim that HermesBaby follows their processes.

Use **Engineering Handbook** for the whole reference, and **playbooks** for repeatable operational procedures within it. A playbook is a more approachable name for a documented course of action; an SOP (standard operating procedure) emphasizes a standardized, controlled procedure. A playbook may contain a mandatory SOP, recommended steps, alternatives or decision branches. The term alone does not determine its normative force. State applicability, obligations and required evidence explicitly.

Use **tailoring** for the project-level document, not project profile or project conventions. Tailoring is the deliberate selection, adaptation and application of a common engineering baseline to a specific context. A technology profile describes a reusable technical context; it is not the record of a project's individual tailoring decisions.

## Candidate extractions

The following is an initial extraction map, not authority to delete or weaken source material. WP-21 reviews each source section, with a record of what is shared, generalized, retained or linked. References below identify the immutable preparation baseline; the current destinations are the temporary handbook and project tailoring.

| Existing source                                                                                          | Candidate shared material                                                                   | Tracey-owned application and evidence                                        |
| :------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------ | :--------------------------------------------------------------------------- |
| [Standards][baseline standards]                                                                          | Reference framework, applicability, assessment, conformance evidence and maturity approach. | Exact editions selected, applicable clauses, gaps, rationale and assessment. |
| [Quality][baseline quality]                                                                              | Quality model, risk-based objectives, indicators, evidence and corrective action.           | Priorities, thresholds, trace integrity, workload and actual evidence.       |
| [Methodology][baseline methodology]                                                                      | Workflow, feedback paths, TDD, feasibility, technical writing, review, Definition of Done.  | Concrete requirements, scenarios, experiments, changes and gate status.      |
| [Tool assurance][baseline tool assurance]                                                                | Intended-use assessment, failure consequences, independent checks and supplier evidence.    | Tracey failure modes, mitigations, limitations and release-specific facts.   |
| [Contributing](https://github.com/hermesbaby/sphinx-tracey/blob/main/CONTRIBUTING.md) and agent guidance | Contribution discipline, Git workflow, human/AI parity, source hygiene and review gates.    | Actual commands, paths, locks, exclusions and repository instructions.       |
| [Software design](../../03-specification/03-software-design/index.md)                                                                 | ADR method, separation of concerns and release/versioning process patterns.                 | Architecture, technical decisions, configuration and release implementation. |
| [Test specification](../../04-verification-and-assurance/02-test-specification.md)                                                  | Test design, independent oracles, regression and integration verification practices.        | Scenario definitions, exact expectations, fixtures and results.              |
| [Feasibility](../../04-verification-and-assurance/03-technical-feasibility/index.md)                                                                   | Experiment format, criteria, evidence quality and decision feedback.                        | Hypotheses, experiments, environment, outcomes and limitations.              |
| [Continuation](../../05-development-and-maintenance/08-evidence-ledger/index.md)                                                                       | Work-package planning, release gates, evidence retention and status semantics.              | Actual WPs, release scope, statuses and immutable evidence links.            |
| [Review findings](../../05-development-and-maintenance/07-review-findings.md)                                                                 | Finding lifecycle, severity, disposition and closure criteria.                              | Actual findings, identifiers, affected revisions and closure evidence.       |
| Documentation build and layout guidance                                                                  | Docs-as-code structure, readable output, linting, adaptive presentation and review.         | Exact Sphinx options, artwork, layout code, dependency pins and checks.      |

Generalization of a practice preserves the full method and rationale while separating the technology-dependent mechanism or product context. Extraction transfers already reusable material and maintains its ownership and references. Neither is permission to reduce precise obligations to slogans. For example, generalize dogfooding as using one's own tool for meaningful engineering work with independent verification; retain Tracey's obligation to exercise each new or materially changed directive in the binder, including actual HTML/PDF output and specified other-builder behavior.

The quality model and standards assessment methods are common; Tracey's specific quality priorities and assessment evidence are not universal. Likewise, Git integration and release discipline may be common while project-specific CI jobs, platform matrices, versions, package distribution channels and accepted limits differ. Where no difference is justified, the shared practice remains the baseline.

## Proposed handbook content and structure

The handbook is organized by purpose, not by the history of the source documents.

| Chapter             | Intended content                                                                             |
| :------------------ | :------------------------------------------------------------------------------------------- |
| Philosophy          | Engineering values, evidence over assertion, simplicity, human-readable documentation.       |
| Methodology         | Iterative specification-driven engineering, feedback, TDD, feasibility, reviews and quality. |
| Standards           | Reference framework, applicability, tailoring, conformance and tool assurance.               |
| Conventions         | Writing, item terminology, Git, docs-as-code, repository and presentation conventions.       |
| Technology profiles | Applicability and rationale for Python, Sphinx/MyST, CLI, shell, CI or other technologies.   |
| Playbooks           | Repeatable workflows for development, reviews, verification, releases and corrective action. |

The first four chapters may grow into directories as needed; technology profiles and playbooks are directories from the start. Use the existing Filetree organization and per-folder indexes as appropriate. Maintain editable figure sources in the handbook's own figure directory. Technology-specific executable resources are separately licensed as described below.

A playbook should identify its purpose, applicable contexts, triggers, inputs and preconditions, roles, steps or decision branches, expected outputs, verification and evidence, failure handling and completion criteria. Avoid duplicating the underlying rationale across procedures; refer to the relevant methodology or standard. Preserve mandatory steps where their scope applies.

## Tailoring and technology selection

The project tailoring document records how the common baseline is applied rather than rewriting the handbook. It identifies the handbook revision, project context, applicable choices, explicit deviations or exclusions and rationale, supplementary obligations, and the evidence or responsible activity that demonstrates adherence. It may say that a shared practice applies without modification. Keep product specification and evidence in their usual documents; use trace links rather than copy definitions.

Candidate tailoring dimensions include product type and intended use, risk and assurance needs, platforms, programming languages, toolchain, package and release channels, supported outputs, deployment context, and applicable standards. A tailoring decision cannot remove an externally mandatory normative provision or existing approved project obligation without the appropriate scope and approval process. No project-specific method is presumed necessary until its rationale has been established.

### BATS as a case study

[Bats (Bash Automated Testing System)](https://bats-core.readthedocs.io/) is a candidate technology profile, not a universal engineering requirement. The handbook should explain why a dedicated shell-level test framework might add value, when to use it, and when a different mechanism already supplies the required evidence.

| Context                          | Assessment of potential value                                                                   |
| :------------------------------- | :---------------------------------------------------------------------------------------------- |
| Shell scripts and wrappers       | Useful for executable shell contracts, argument parsing, exit status, environment and files.    |
| Installation and CLI workflows   | Useful if the supported workflow uses Bash and realistic command-level behavior is untested.    |
| Native cross-platform Python CLI | Python subprocess and integration tests may express the same contracts with fewer dependencies. |
| Pure Python internals            | Unit and integration tests are better suited; adding a shell wrapper offers little by itself.   |
| Windows-native workflows         | Bash-based tests alone cannot establish native Windows behavior.                                |

HermesBaby's executable wrappers and installation workflows may benefit from shell-level tests where they exist and are important. Tracey's primarily Python implementation, Typer CLI, existing subprocess tests and Windows/Linux CI already provide substantial command-level evidence. Inspect those tests for unverified externally observable behavior before adding BATS. Prefer a focused test of a real gap over duplicate tests or a second framework solely for consistency. Compare maintenance cost, portability, test oracle independence and CI setup. Record the decision and its rationale in the project tailoring; do not remove existing tests or infer that BATS is unnecessary everywhere. At planning, applicability assessment was allocated to WP-21 rather than deciding to introduce or prohibit BATS. The completed assessment is in the product tailoring.

## Planned transition

WP-21 prepares the handbook inside Tracey's binder first. The approved structure uses explicit alphabetical suffixes to avoid indistinct ordering between the two engineering entries.

```text
sphinx-tracey/
└── docs/
    ├── index.md
    ├── 00-a-engineering-handbook/
    │   ├── index.md
    │   ├── 01-philosophy.md
    │   ├── 02-methodology.md
    │   ├── 03-standards.md
    │   ├── 04-conventions.md
    │   ├── 05-technology-profiles/
    │   ├── 06-playbooks/
    │   └── _figures/
    ├── 00-b-engineering-tailoring.md
    ├── 01-user-guide.md
    ├── 02-software-requirements.md
    ├── 03-software-design.md
    ├── 04-software-test-specification.md
    ├── ...
    └── 99-review-findings.md
```

WP-22 transfers the contents of the temporary handbook directory to the separate repository's `docs/` directory and renames the local tailoring document.

```text
hermesbaby/engineering-handbook/
└── docs/
    ├── index.md
    ├── 01-philosophy.md
    ├── 02-methodology.md
    ├── 03-standards.md
    ├── 04-conventions.md
    ├── 05-technology-profiles/
    ├── 06-playbooks/
    └── _figures/

hermesbaby/sphinx-tracey/
└── docs/
    ├── index.md
    ├── 00-engineering-tailoring.md
    ├── 01-user-guide.md
    ├── 02-software-requirements.md
    ├── ...
    └── 99-review-findings.md
```

```{figure} ../../_figures/handbook-transition.svg
:alt: The existing binder is generalized in place during the preparation work package, inventory federation is developed in parallel, and extraction follows both.

Preparation precedes extraction; federation and preparation can proceed independently. The snapshot namespace is a prerequisite for extraction.
```

### Preparation baseline and section map

The WP-21 preparation baseline is [84de7e8](https://github.com/hermesbaby/sphinx-tracey/commit/84de7e84c2fe94828484043b407c3109d4eed57d). At that baseline, the target handbook repository had main at [2b7bed7](https://github.com/hermesbaby/engineering-handbook/commit/2b7bed71c444bc4ab738ecb5e2513362a918e190). The following map classifies source sections before moving them. It is not approval of a rewritten counterpart. Review each shared destination together with the retained tailoring against its source at that baseline. Keep the existing source in force until the transition is independently reviewed.

**Standards and conformance.** Map the purpose and boundaries, reference framework, applicability, initial mapping/assessment, traceability of conformance and adoption roadmap to the standards chapter. Generalize the assessment method, distinction between reference selection and normative conformance, authorized access to editions, and requirement-to-evidence mapping. Retain the selected editions, Tracey applicability judgments, product-domain limitations, concrete assessment gaps and staged adoption commitments in tailoring. Keep the source standards links and do not infer compliance across the ecosystem.

**Quality management.** Map quality objectives, conversion of objectives to evidence and workflow integration to the methodology and standards chapters. Generalize the quality model, measurable criteria, independent evidence, risk-based review and corrective-action loop. Retain Tracey's nine-characteristic priorities, trace-integrity objectives and indicators, intended-use risk/release decisions and absence of approved quantitative limits. The quality-cycle diagram can accompany the common method.

**Development methodology.** Map the workflow and all eight feedback paths, feasibility method, SOLID/KISS/DRY/YAGNI, TDD and transformation-priority practice, review lifecycle, Definition of Done and integration discipline to methodology and corresponding playbooks. Map the technical writing reference framework, language by document purpose, normative verbs, general conventions and bidirectional meaning-preserving procedure to conventions. Retain Tracey's mandatory per-directive dogfood, exact HTML/PDF and other-builder witnesses, executable tutorial oracles, Tracey trace checks, repository-specific commands and release states in tailoring. The abstract workflow and feedback diagram belongs to shared guidance; retain exact Tracey implications through tailoring.

**Documentation identity and presentation.** Map the why of revision-identifiable documents, authoring and rendered-output review, and adaptive placement/width objectives to conventions and Sphinx technology guidance. Retain the approved Tracey cover text, artwork, layout measurements, page furniture, PDF configuration and local implementation, source metadata macros, specific float heuristic, pagination thresholds, geometry probe, and actual test/checker obligations in tailoring or existing product infrastructure documentation. Do not copy the brand artwork as handbook-owned content; preserve the pinned source and separate license.

**Tool assurance.** Map intended-use/impact classification, independent oracles, failure consequences, version-specific supplier evidence, and user-context qualification responsibility to the standards chapter. Retain Tracey's derived identities/relationships and limitations, illustrative failure-mode table and candidate assurance measures, specific version evidence, product risks, and regulatory disclaimers in tailoring. The assurance-boundary figure may be generalized only if the supplier/user distinction and applicability conditions remain intact.

**Contributor and agent instructions.** Map coherent increments, integration rules, parity for humans and AI, style and exclusion rationale, independent review and safe experiments to methodology/conventions/playbooks. Keep the actual reading order, paths, command sequence, dependency pins, exclusions, source-write restrictions, editor settings and repository Git rules in the root contributor instructions and tailoring. These entry points must remain usable without depending on an unavailable handbook build.

**Software design and test specification.** Map the approach to ADRs, separation of concerns, release control, source-quality gates, independent oracles, positive/negative/boundary fixtures, regression, actual output inspection, and integration verification to methodology/playbooks. Keep every identified design decision and risk, architecture, interface, algorithm, schema, compatibility constraint and test scenario in the product. Keep exact ChronVer convention and release implementation, release permissions, builder targets and package checks in Tracey's design. Do not transplant identified test scenarios or their historical results into the handbook.

**Feasibility, continuation and review register.** Map hypothesis/evidence format, limitations, work-package planning and gate/status semantics, and the finding lifecycle/closure criteria to playbooks. Retain all experiment IDs, raw historical evidence, product workload proposals, approved scope, work packages, decisions, release-gate statuses, findings and exact immutable evidence links in the product. Do not create a second authoritative historical ledger. Maintain the existing exclusion policy and fixture bytes.

**Figures and rights.** The five candidate figure sources are present in the baseline: standards framework, standards evidence mapping, quality evidence cycle, development workflow (editable Draw.io SVG) and tool assurance boundary. Their Git blobs are recorded in the baseline; the workflow is last changed at bd87d31, the others at d8feec4. Check captions, diagram text and any external material before moving or adapting them. The original source history and existing MIT grants must be preserved; source history alone does not establish a right to relicense every contribution. Keep separate brand and historical-license notices, do not move product artwork, and verify copyright and attribution scope before applying the agreed handbook licenses. No license change is made by this preparation increment.

### Tracey tailoring assessment of shell tests

Inspect the actual supported interfaces before selecting BATS. Tracey's package uses a native Python/Typer console command. The standalone CLI acceptance fixtures in `tests/integration/test_analysis_cli.py` run subprocesses, asserting exit status, JSON and error output, invalid arguments, incomplete quality-gate evidence, source-byte consistency and absence of edits. Inventory/allocation tests in `tests/integration/test_inventory.py` exercise explicit invocation, write isolation, rejected inputs and stale evidence. The implementation and compatibility CI runs include Linux and Windows; the release plan also requires installed-distribution checks. These tests do not depend on a Bash wrapper.

The repository does have a Bash TinyTeX setup script at `.github/scripts/setup-tinytex.sh`. Its contract includes the pinned archive/checksum, explicit tool paths, installed package evidence and a fail-closed CI build. The documentation CI exercises it on Linux; this does not demonstrate every failure path in isolation. Shell-level tests could add evidence for that script if a concrete gap warrants it. BATS is not selected for Tracey's Python CLI at this stage because adding a second framework would duplicate existing cross-platform contract tests. Keep the pinned setup script and its failure controls under review during quality and release preparation; do not treat this assessment as a universal rejection of BATS or as verification of untested Bash behavior.

Before WP-21 closure, turn the map into the agreed temporary chapter tree and explicit tailoring, compare the actual source and derived traces, review licenses/attribution, and perform strict builds and independent semantic review. This map alone does not satisfy those acceptance criteria.

### Prepared structure and independent comparison

The temporary chapters and project tailoring are now established in the preparation branch. The four original engineering documents are replaced by the shared handbook and product tailoring, with root contributor links and native indexes updated. The shared content has no dependency on product-relative files. The development-workflow, standards framework, standards evidence and quality-cycle figures move unchanged; the tool-assurance diagram replaces the Tracey-specific supplier label with a generic one. The original source files and SVGs remain accessible through the immutable baseline.

The source history at the preparation baseline records Alexander Mann-Wahrenberg and an AI contributor identity (Claude) in the selected source paths and contributor instructions. The existing repository license and copyright notice are MIT, copyright 2026 Alexander Mann-Wahrenberg. Preserve that notice and the original MIT grants in the extraction attribution; brand artwork remains product-owned with its applicable separate license. This is a source inventory, not an assurance of third-party rights; confirm attribution and rights at WP-22 before applying the agreed handbook licenses.

Independent semantic review compared the prepared revision with the original merge baseline. No blocking preservation defects were found. The reviewer recommended explicitly carrying the relocated philosophy and writing conventions into mandatory reading and describing the shared quality model without Tracey-specific priorities. Both recommendations are applied in the refinement. Strict rendered CI and final verification remain prerequisites to acceptance.

### Meaning and trace preservation

Before restructuring, capture the exact approved baseline and inventory the sections, identified items, obligations, rationale, examples, diagrams, references and evidence. Record the mapping to destination sections, including material retained in the product. Review the revised wording plus tailoring against the original in both directions. Preserve actors, conditions, normative strength, limits, exceptions, acceptance criteria, risk and implementation status. Identify uncertainty rather than resolve it silently.

Reuse existing illustrations where they carry reusable engineering meaning: the development workflow and feedback paths, quality evidence cycle, standards framework and provision-to-evidence mapping, and tool-assurance boundary. Review their captions, terminology and product-specific labels before moving them; retain Tracey-specific variants locally where they communicate real product detail. Reuse editable sources, preserve attribution and keep the figure with the document that owns its meaning. Existing product architecture, scope and interchange figures remain in the product binder.

Keep identifiers and relationships stable. If scoping or ownership must change during the cross-repository move, explicitly map project/source provenance and verify destinations, integrity and the effective registry; do not create duplicate authoritative definitions, quietly renumber identifiers or claim equivalence based on links alone. Update relative links, native Sphinx labels, Filetree indexes, figure paths, contributor and agent instructions, and any tests that locate source material. Preserve historical immutable evidence links. Compare baseline and resulting trace exports, diagnostics and the actual rendered HTML and PDF; obtain independent semantic review. Any genuine engineering obligation change requires separate approval.

## One-way traceability architecture

The handbook owns shared engineering items and publishes its own inventory. Consumers own their project tailoring, requirements, decisions and evidence and can refer to shared identifiers. The handbook's build does not know, fetch or require their repositories or inventory; it may itself use Tracey as a versioned tool dependency, which is not an authored dependency on Tracey's product specification.

```{figure} ../../_figures/handbook-inventories.svg
:alt: Each project publishes its own inventory and consumes the handbook inventory read-only. The handbook publishes independently. A separate analysis consumer can read all inventories.

Independent ownership and publication; arrows point from a reader to the inventory read, except arrows explicitly labeled publish.
```

The existing single Git inventory mechanism enables cross-document traceability, but sharing one publication repository for unrelated projects couples permissions and lifecycles. The federation allocated to G3b in REQ-068, ADR-023 and TST-54 separates explicit read inputs from at most one publication destination. The target `tracey_inventory` setting accepts a single string for read/write, a list of strings for read-only federation, or a mapping with explicit `consume` and optional `publish`. The WP-20 implementation uses this interface; its independent verification evidence is recorded in the continuation ledger.

Use a preinitialized orphan `inventory` branch in the handbook repository as its publication destination, with `https://github.com/hermesbaby/engineering-handbook.git@inventory` (ADR-024). Store snapshots under `.tracey/snapshots/` (ADR-025). This keeps generated inventory history separate from authored sources while preserving the independent publication and consumption relationship. WP-22 implemented and verified this usage after storage-ref verification in WP-20.

For the handbook, use only its own publication destination. A project can consume the handbook and publish to its own destination. An independent analysis context may explicitly consume both for backlinks or cross-project quality queries. No automatic upstream discovery, private-to-public data propagation, write to consumption-only inventories, or implicit reverse authored dependency is permitted. Cross-inventory conflicts, access failures and incomplete evidence follow the implemented federation design; they cannot establish successful global verification.

The design avoids a circular document dependency even when Tracey itself is the first consumer. Before extraction acceptance, demonstrate that the handbook builds and publishes with consumer inventories absent or inaccessible, and that consumers resolve references without write access to the handbook. Check backlinks in a separately configured read-only analysis context and preserve revision-specific evidence.

## Licensing policy

The agreed target for the Engineering Handbook is a dual-content licensing policy, not a dual-license choice for every file:

- Original executable source code, scripts, test code and executable examples: MIT.
- Original engineering methodology, methods, philosophy, playbooks, standards guidance, prose, illustrations and other non-code documentation content: [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) (CC BY-SA 4.0).

The choice supports broad reuse of software while requiring appropriate attribution and share-alike treatment for shared adaptations of the licensed documentation. Clearly mark mixed documents so that identifiable executable examples intended for reuse are MIT and surrounding prose and illustrations are CC BY-SA 4.0. Classify source by purpose, not only file extension: diagram description source is documentation artwork unless it contains separately licensed executable code. At extraction, provide the full license texts, copyright/attribution notices, explicit scope and suitable per-file or mixed-content notices (for example SPDX identifiers `MIT` and `CC-BY-SA-4.0`). Verify rights for material contributed by others, keep existing third-party terms and attribution, and link to standards instead of republishing protected normative text. The policy does not revoke earlier grants or relicense third-party work.

CC BY 4.0 would also permit broad distribution and adaptation but would not express the selected share-alike intent. Noncommercial or no-derivatives variants are not selected because the handbook is intended to be adapted and used in commercial as well as open-source engineering. These are selection rationales, not a legal assessment of individual downstream uses.

This chapter records the target policy; the existing Tracey MIT license, package metadata and repository-wide license notices are not changed by this planning increment. Any additional relicensing of Tracey's own non-code material and mixed-source implementation requires explicit scope and rights review. Apply the agreed licensing policy to transferred handbook content in WP-22; review the associated notices during preparation.

## Decisions and alternatives

| Decision                  | Alternative not selected                                                     | Rationale                                                                    |
| :------------------------ | :--------------------------------------------------------------------------- | :--------------------------------------------------------------------------- |
| Shared handbook           | Maintain separate equivalent engineering manuals in each repository.         | Avoid duplication, divergence and repeated evidence of rationale.            |
| Generalize before moving  | Immediately copy the existing Tracey-specific engineering documents.         | Preserve precision and review the shared/project boundary before transfer.   |
| Explicit tailoring        | Impose every technique everywhere or maintain unrelated project profiles.    | Common principles can govern different contextual practices.                 |
| Handbook plus playbooks   | Name the entire repository playbook or call every document an SOP.           | Reference material and procedural instructions serve different purposes.     |
| Ordered prefixes          | Use two equally ranked 00-prefixed names and rely on lexical name sorting.   | Encode the intended order explicitly and remove the temporary suffix later.  |
| Technology rationale      | Mandate BATS across the ecosystem without checking evidence gaps.            | Testing should add evidence, not merely duplicate a technology choice.       |
| Independent inventories   | Publish all projects into one shared inventory or write to every input.      | Independent ownership, access control, lifecycle and one-way dependency.     |
| One configuration key     | Separate read/write settings or choose the writable inventory by list order. | Explicit permissions with a compact single-inventory shorthand.              |
| Content-specific licenses | MIT for all content, CC for executable code, or noncommercial restrictions.  | MIT code reuse, documented attribution and share-alike for handbook content. |

The detailed inventory alternatives and exact interface semantics are maintained in ADR-023. The alternatives above are decisions about handbook creation; no new Tracey runtime requirement is introduced here beyond the already planned federation.

## Work-package completion criteria

**WP-21 — Engineering Handbook preparation:** Classify and map all candidate material; establish the temporary structure and project tailoring; make the BATS applicability assessment; review reusable figures, existing engineering obligations, references and licensing scope. Demonstrate semantic and trace preservation with independent review and strict rendered documentation. Record remaining questions, approved scope changes and exact revision evidence. The prepared binder must be self-contained before extraction.

**WP-22 — Engineering Handbook extraction:** Requires accepted WP-21 and working federation and snapshot namespace from WP-20 and WP-23 for cross-repository traceability. Establish the standalone handbook with its licenses, source history/attribution and independent build; migrate the reviewed content and rename tailoring as planned. Verify consumer and handbook builds, one-way access, independent publication, external references, backlinks in a separate context and preserved product obligations. Record exact repositories, revisions, test results and outputs. G3b allocated these work packages to Release 1; the continuation ledger records their completion and verification. G3 acceptance for its original scope remains unchanged.

The [continuation ledger](../../05-development-and-maintenance/08-evidence-ledger/index.md) owns work-package status. Update it with factual evidence as progress is made.

[baseline standards]: https://github.com/hermesbaby/sphinx-tracey/blob/84de7e84c2fe94828484043b407c3109d4eed57d/docs/00-a-standards-and-conformance.md
[baseline quality]: https://github.com/hermesbaby/sphinx-tracey/blob/84de7e84c2fe94828484043b407c3109d4eed57d/docs/00-b-quality-management.md
[baseline methodology]: https://github.com/hermesbaby/sphinx-tracey/blob/84de7e84c2fe94828484043b407c3109d4eed57d/docs/00-c-development-methodology.md
[baseline tool assurance]: https://github.com/hermesbaby/sphinx-tracey/blob/84de7e84c2fe94828484043b407c3109d4eed57d/docs/00-d-tool-assurance.md
