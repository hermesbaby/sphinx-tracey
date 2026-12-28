# Development methodology

**DR;TL:** Develop specification-driven, test-driven increments. Elicit requirements, elaborate design (including optional risk-driven feasibility experiments), specify tests and user-facing behavior, implement in small TDD cycles, verify and integrate. Correct defects at their source and keep the specification binder consistent. Apply the same methodology to human and AI contributors.

The [standards and conformance](00-a-standards-and-conformance.md) framework explains the selected engineering references and assessment strategy; [quality management](00-b-quality-management.md) and [tool assurance](00-d-tool-assurance.md) identify complementary quality and confidence objectives. Assess relevant impacts within the existing workflow; planned conformance objectives do not change the approved release baseline.

The [Engineering Handbook creation plan](14-engineering-handbook-creation.md) records how this methodology is to be generalized for the HermesBaby ecosystem while preserving Tracey-specific obligations. Until the planned migration is accepted, this document remains the applicable methodology for Tracey.

## Development workflow

The preferred progression applies to each coherent development increment, not to the whole product as a one-pass waterfall. Solid arrows show the preferred progression. Dashed arrows show representative feedback paths when discoveries or failures require revisiting an earlier activity.

```{figure} _figures/development-workflow.drawio.svg
:alt: Development workflow showing seven stages, an optional feasibility experiment during design, and eight dashed feedback paths.

Development workflow and feedback paths.
```

The following activities apply proportionately to the scope and risk of the change. Assess the impact on every relevant artifact; do not make gratuitous document changes.

| Activity                    | Expected outcome                                                                                                         |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| 1. Requirements engineering | Elicit, analyze, refine, agree and specify requirements and acceptance criteria; record the impact on existing ones.     |
| 2. Software design          | Evaluate architectural consequences; apply SOLID principles and appropriate patterns; resolve significant uncertainties. |
| 3. Test specification       | Specify positive, negative, boundary and regression scenarios with objective expected outcomes and requirement traces.   |
| 4. User guide               | Describe intended user-facing behavior, usage, limitations and examples before implementing it.                          |
| 5. Implementation           | Evolve executable test code and production code using TDD, the Transformation Priority Premise and refactoring.          |
| 6. Verification             | Run applicable tests and quality checks; inspect results and actual outputs; reconcile specifications and evidence.      |
| 7. Commit and integrate     | Record coherent increments, keep the default branch buildable and integrate verified changes under the Git workflow.     |

Relevant artifacts: [requirements](02-software-requirements.md), [design](03-software-design.md), [test specification](04-software-test-specification.md), [user guide](01-user-guide.md), [technical feasibility](05-feasibility/index.md) and [continuation](06-continuation.md).

### Feedback paths

| Path | Discovery                        | Return to                |
| ---- | -------------------------------- | ------------------------ |
| F1   | Hypothesis not confirmed         | Software design          |
| F2   | Requirement conflict             | Requirements engineering |
| F3   | Untestable requirement           | Requirements engineering |
| F4   | Usability issue                  | Requirements engineering |
| F5   | Architectural/design deficiency  | Software design          |
| F6   | Missing verification scenario    | Test specification       |
| F7   | Implementation defect            | Implementation           |
| F8   | Test specification defect        | Test specification       |

Correct a defect at the level where it originated, not merely where it was discovered. For instance, a failing test that exposes an incorrect requirement returns to requirements engineering via the test specification; it must not be made green by hiding the inconsistency. Revisit all downstream affected artifacts. Obtain product-owner agreement for altered observable behavior, normative contradictions or scope changes; engineering choices within approved requirements can be resolved by the implementer.

## Technical writing and semantic preservation

The engineering documentation serves human readers first, including readers whose first language is not English. It uses clear, natural American English and precise engineering terminology. A specification describes the product and its obligations; it is not an implementation prompt. The writing conventions apply equally to human and AI contributors.

### Reference framework

The following sources inform the project conventions. Their adoption is selective; the project does not claim conformance to these publications.

- [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html) provides the requirements-engineering context and the basis for well-formed requirements.
- [INCOSE Guide to Writing Requirements, version 4 (2023), summary sheet](https://www.incose.org/docs/default-source/working-groups/requirements-wg/guidetowritingrequirements/incose_rwg_gtwr_v4_summary_sheet.pdf) provides practical guidance on necessary, appropriate, unambiguous, complete, singular, feasible, verifiable, correct and conforming requirements.
- [ISO/IEC Directives, Part 2, clause 7](https://www.iec.ch/standards-development/isoiec-directives-part-2) provides the convention for differentiating obligations, recommendations, permissions and capabilities.
- [ASD-STE100, Issue 9 (2025)](https://www.asd-ste100.org/about_STE.html), especially its descriptive-writing guidance in Part 1, informs readability, terminology consistency, sentence structure and the distinction between description and procedure. The controlled dictionary and fixed sentence-length limits are not mandatory.
- The [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/global-communications/writing-tips) and [Google Developer Documentation Style Guide](https://developers.google.com/style/voice) provide complementary guidance for natural, readable software documentation.

### Language by document purpose

| Content                           | Preferred formulation                                                                                     |
| --------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Stakeholder needs                 | Declarative statements describing what stakeholders need and why.                                         |
| Normative software requirements   | Explicit subject, normative verb, required behavior or property, and applicable conditions and limits.    |
| Architecture and design           | Declarative present tense describing components, responsibilities, interfaces and mechanisms.             |
| Architectural decisions           | Explicit decision, context, rationale, alternatives and consequences; distinguish proposed from accepted. |
| Test specification                | Preconditions, inputs, actions and objectively observable expected results; imperative for actions only.  |
| User guide                        | Descriptive explanations for concepts and behavior; imperative instructions for user tasks.               |
| Methodology and contributor rules | Clear obligations and direct instructions when addressing contributors.                                   |
| Continuation and backlog          | Factual evidence and status; direct action statements for pending tasks.                                  |

A requirement normally follows the pattern: subject + shall (or shall not) + behavior or property + any conditions, constraints and acceptance criteria. For example, "Tracey shall resolve identifiers using case-sensitive exact matching." The architecture describes the agreed design: "The identity registry uses case-sensitive exact matching." Present-tense design descriptions do not assert that a mechanism is already implemented; implementation status remains explicit and separate.

### Normative language

| Form      | Meaning                                                      |
| --------- | ------------------------------------------------------------ |
| shall     | An obligation imposed by the specification.                  |
| shall not | A prohibition imposed by the specification.                  |
| should    | A recommendation, not a mandatory requirement.               |
| may       | A permitted option.                                          |
| can       | A possibility or capability, not a permission or obligation. |
| must      | An external constraint, where that distinction is necessary. |

Use the same modal meaning consistently. Do not silently convert an obligation to a recommendation, a permission to a capability, or an informative statement to a requirement. The imperative mood is appropriate for steps and contributor instructions, but not for product descriptions or the normal formulation of software requirements.

### General writing conventions

- Use an explicit subject and active voice when that clarifies responsibility. Passive voice is appropriate when the actor is irrelevant or already clear.
- Prefer complete sentences, short focused paragraphs and one principal idea per sentence. Use headings, lists, tables and diagrams when they communicate the structure more clearly than prose.
- Use one consistent term for each engineering concept. Preserve exact technical terms, identifiers, API names, grammar and source syntax; introduce definitions rather than substitute approximate synonyms.
- Prefer direct, precise wording over telegraphic fragments, unnecessary abstractions, repetition and vague qualifiers. State conditions, limits, units, exceptions and responsibility explicitly when established.
- Requirements should be independently understandable and verifiable. Prefer singular requirements for new specifications; use separate statements within an existing artifact when this improves readability without changing scope. Do not split or merge existing identified artifacts as a purely editorial operation.
- Keep normative text, rationale, examples, planned behavior and observed evidence distinguishable. An illustrative example is not an additional requirement or verification result.
- Treat readability targets as guidance, not a mechanical word-count gate. Semantic precision takes precedence over brevity and sentence-length targets.

### Meaning-preserving editorial revisions

A linguistic revision is a refactoring of the specification, not a change to the agreed product. Before editing, identify the exact baseline revision. Compare each revised artifact with its original and preserve all obligations, prohibitions, permissions, optionality, actors, conditions, logical operators, quantifiers, limits, exceptions, error handling, acceptance criteria and implementation or verification status. Preserve intended ambiguity if resolving it would require a product-owner decision; record the issue separately rather than guess.

Keep artifact identifiers, defining anchors, structural scopes, relationship types and endpoints, and authored trace references intact. Do not alter literal examples, grammar, decision tables, code, historical evidence or test inputs while improving surrounding prose unless separately justified and approved. For Tracey's own dogfood documentation, wording and structural changes can affect recognized occurrences and typed edges even when the prose appears equivalent.

Review the old and new text artifact by artifact, checking that the revised statement implies the original and the original implies the revised statement. An excluded option must not become merely optional. An explicit verification activity must not become only a statement of its expected result. Introducing a grammatical subject must neither impose a new component responsibility nor broaden the scope of an obligation. Preserve the approval status of planned capabilities separately from implementation status. Use an independent reviewer when available. Compare the derived trace models from the baseline and revision for artifact identities, families, semantic edges, authored reference ownership and diagnostics; allow only justified presentation and source-position differences. Verify applicable regression tests and strict documentation builds with actual HTML and PDF output. Automated checks supplement semantic review but cannot establish equivalence of natural-language specifications on their own.

Record the baseline, the scope of the editorial change, semantic-review results, trace comparison and build evidence. Keep editorial changes separate from changes of behavior, requirements, decisions or evidence. If equivalence is uncertain or the original is inconsistent, stop the affected rewrite and obtain product-owner agreement in a separate change.

## Feasibility experiments

Feasibility experiments are optional, risk-driven activities within software design. Resolve significant technical uncertainties with targeted experiments before committing to the affected production implementation. An experiment records its motivation, hypothesis, objective acceptance criteria, minimal isolated prototype, reproducible results, conclusion (confirmed, rejected or partial), limitations and implications for the design.

Record experiments and evidence in [technical feasibility](05-feasibility/index.md), including exact dependency versions, platform, input fixtures, commands and observed outputs. A failed or partial experiment informs a design revision or further investigation. Do not mark the gate complete if a critical uncertainty remains. An experiment is not production acceptance evidence; its code is disposable by default and any production reuse must meet the same implementation and verification requirements as other code.

## Engineering principles and test-driven implementation

- Apply SOLID principles, separation of concerns and suitable design patterns where they improve the design. Keep the semantic core independent of source adapters, rendering and infrastructure.
- Prefer simplicity (KISS), avoid duplication of knowledge (DRY), and avoid speculative features and abstractions (YAGNI).
- Record significant architectural choices and their rationale in ADRs; update the detailed design when evidence changes a decision.
- For new or corrected behavior, write a focused executable test first, observe it fail for the intended reason (red), implement the smallest appropriate change that makes it pass (green), and refactor without changing verified behavior.
- Use Robert C. Martin's [Transformation Priority Premise](https://blog.cleancoder.com/uncle-bob/2013/05/27/TheTransformationPriorityPremise.html) to guide the choice of successive tests and small behavior-changing transformations. Prefer gradual generalization over prematurely complex implementations.
- For behavior-preserving refactoring, establish passing regression coverage before changing structure. Keep test code maintainable and independent of implementation details where possible.
- Link applicable tests to the requirements and test scenarios they verify. A declared trace is not proof of execution or success.
- Check actual Sphinx HTML and compiled PDF destinations where relevant, not just successful compilation; use independent fixtures alongside dogfooding.

**Conversation-independent engineering continuity.** The version-controlled specification binder is the authoritative engineering memory of the project. Its requirements, decisions, rationale, implementation status, review findings and verification evidence shall enable any qualified human or AI contributor to resume development without relying on previous conversations.

## Directive dogfooding

For every new or materially changed Tracey directive, use the directive for a meaningful live purpose in this project's own specification or user guide as part of the same development increment. A fenced syntax example alone does not count: an actual invocation must be processed by the candidate extension. Prefer a real view of the binder's requirements, decisions, risks or tests rather than introducing artificial artifacts solely to exercise a feature. Document the intended output and verify the actual rendered result, links, filtering and relevant options in strict HTML and compiled PDF with both Tracey and Filetree. For an explicitly builder-specific directive, verify the supported builder's result and the specified behavior (for example omission) in other builders.

Independent positive, negative, boundary and regression fixtures remain mandatory. Dogfooding supplements them, exercises the real documentation workflow and catches integration and presentation failures; it must not create artificial authored traces from generated output. Make the actual documentation invocation and verification evidence part of the same reviewed increment before merging.

## Executable user-documentation examples

Keep tutorials, how-to tasks and the structural reference grounded in the actual user interface. Extract copyable examples directly from the maintained guide/reference into disposable Sphinx projects and verify their observable results, including generated hyperlinks, artifacts, scope, occurrence ownership, relationships, diagnostics and allocation edits where relevant. Check the vocabulary and diagnostic reference against the implementation instead of relying on manually synchronized lists. Keep negative examples and limitations explicit; do not make a documented command appear to work by weakening a test or silently changing the example semantics.

These executable examples complement rather than replace independent behavioral tests and live binder dogfooding. The reference catalog records the expected structural kind, extent and owned references for each positive scope-conformance witness. Keep those documented inputs and their independent oracles synchronized when refining the conformance suite. Planned capabilities are labeled and linked to the continuation ledger rather than demonstrated as implemented.

## Engineering review and corrective actions

Record independent engineering review findings in the [review register](99-review-findings.md). Each finding has a unique, permanent identifier, reviewed revision, severity, status, affected work package and artifact references, reproducible evidence, corrective action, and objective closure criteria. Use ordinary Tracey references to requirements, design decisions and scenarios; a finding is not itself a new normative requirement.

Severity reflects the consequence: Critical (unacceptable safety, security or integrity impact), High (material violation or unacceptable acceptance risk), Medium (significant but bounded gap), or Low (minor issue). Identify blocking findings explicitly. Status is Open, In progress, Resolved (correction implemented), Verified (closure criteria independently checked), Deferred (approved later disposition), or Rejected (documented reason). Record corrective commits, actual verification results and any approved deferral or rejection. Do not equate Resolved with Verified; retain closed findings and never reuse their identifiers.

Resolve findings in priority and dependency order, using the normal specification-driven and test-driven workflow. A blocking finding prevents acceptance of the affected gate and use of the defective behavior as authoritative evidence. Obtain product-owner agreement for scope changes, deferrals or rejected findings that affect approved obligations. Keep the continuation ledger consistent with the register; the register is the detailed source of individual findings, the ledger the work-package and gate overview.

## Definition of done

For each development increment, assess and update the impacted artifacts before integration:

- [ ] Affected requirements are specified and agreed, and acceptance criteria are clear.
- [ ] Affected documentation follows the technical writing conventions; editorial revisions preserve meaning and traces, with review and verification evidence.
- [ ] Software design and relevant ADRs are current; significant technical uncertainties affecting this increment are resolved.
- [ ] Test specification includes applicable positive, negative, boundary and regression scenarios.
- [ ] User guide and reference reflect intended and implemented user-facing behavior; applicable copyable examples are verified in disposable projects.
- [ ] Each new or materially changed Tracey directive has a meaningful live invocation in the project documentation, with its expected behavior verified in supported and other builders as applicable.
- [ ] Production code and test code conform to the design and satisfy the applicable test scenarios.
- [ ] Requirement-to-test traceability is current and passing evidence is recorded.
- [ ] Applicable linting, formatting, tests, documentation builds and CI checks pass.
- [ ] Applicable review findings have recorded dispositions and closure evidence; blocking findings are verified before acceptance.
- [ ] Continuation checklist reflects actual status, remaining limitations and evidence.
- [ ] Changes are coherently committed and follow the approved Git workflow.

This checklist is an impact-based gate, not a requirement to modify unaffected files. Record justified exceptions and partial progress honestly; do not represent incomplete experimentation as verified production behavior.

## Integration, quality and release

During initial implementation, make small coherent commits for minor steps and use feature branches for major increments. Integrate directly into main after applicable checks pass, without pull requests. After acceptance of the first production-grade version, use the pull-request workflow. The repository's `CONTRIBUTING.md` provides commands, Markdown and Python source conventions, lint/format rules and the policy for narrow exclusions; the [software design](03-software-design.md) specifies infrastructure, ChronVer and release gates.

The methodology applies equally to human and AI contributors. Neither may bypass requirements, design or verification merely because implementation is easy to generate.

(pdf-document-identity)=

## Identity and provenance of generated documentation

### Why

Engineering documentation is a controlled source artifact, but exported PDF pages often circulate separately from Git or from the complete document. Readers must be able to identify the project, document, revision and source repository from an individual printed page. The cover and running page furniture therefore provide human-readable provenance, not a second source of truth or a certification of review, approval or release. A dirty working tree must be visible because the commit alone cannot identify uncommitted content.

The design also makes the official association with the HermesBaby ecosystem explicit while keeping the individual project's identity primary. The restrained, left-aligned layout uses the common brand palette and existing artwork, leaving the document content dominant.

### What

- The A4 cover uses the approved left-aligned A3.1 arrangement: official sphinx-tracey artwork, project name, the exact slogan `"Sphinx, trace why!"`, document title, a three-line subtitle with uniform 17 pt baseline spacing in 12 pt type naming the user guide and reference, requirements, architecture and detailed design, test specification, technical feasibility and development plan, version and configured author, followed by source and build provenance in a two-column grid.
- Show a clickable canonical project repository URL, Git describe, full commit SHA, branch, nearest reachable release tag, commits since that tag, working-tree state, commit and build timestamps in UTC, documentation source directory and organization.
- End the cover with the detailed, official HermesBaby typewriter artwork, the wording "Part of the HermesBaby ecosystem" and a clickable organization URL.
- Use the H3 information hierarchy with H1's unshaded design on all numbered interior pages: small project artwork, project and document titles on the left; version and current top-level section on the right; thin orange header separator. Use a thin Metal footer separator, Git describe and clickable repository on the left; branch, working-tree state and current page of total on the right. Use monospaced Git identifiers and consistent odd/even alignment. The cover is unnumbered; the table of contents and all following pages are numbered starting at one.
- Use the canonical five-color [HermesBaby palette](https://github.com/hermesbaby/.github/blob/main/branding/README.md) and unmodified artwork. Do not duplicate the large ecosystem logo on interior pages or use decorative backgrounds in the running header or footer.

### How

This is presentation infrastructure local to the documentation repository, not a feature or runtime dependency of the sphinx-tracey extension. Keep the existing Sphinx howto class and pinned TinyTeX/pdfLaTeX build. The source template and build helper reside in `docs/_pdf/`; only the LaTeX builder generates the metadata macros and converts the SVG artwork to vector PDF in its output directory. Neither generated PDF artwork nor rendered documents are committed. Substantial native tables are rendered as multipage tables in the LaTeX builder to preserve the running-page margins; this is a presentation-only change. HTML continues to use the native theme and the project's existing SVG.

For an offline, reproducible PDF build, retain a byte-identical copy of the official detailed [HermesBaby SVG master at the pinned revision](https://github.com/hermesbaby/.github/blob/7970ed08663f67b9431c232e7ff73340747ffdcb/branding/hermesbaby-logo.svg) alongside its applicable brand license. This is a build input, not a new artwork variant; changes must be sourced from the authoritative repository and the pin and license updated together. The project's own logo remains sourced from its existing branding directory.

Derive metadata from the actual checked-out Git repository, using the existing ChronVer release-tag convention. CI must check out complete history and tags. If no release tag is reachable, show Unreleased and no distance; if available history is shallow, do not claim a release version or complete tag distance. A detached HEAD, unavailable Git metadata and dirty working tree are explicit states. Do not include credential-bearing remote URLs or working-tree filenames. The cover links to the canonical repository, not an arbitrary checkout remote. The configured author is authoritative, and build time uses UTC (honoring a valid SOURCE_DATE_EPOCH for reproducible builds). An exact clean release tag is distinct from a development revision; neither represents formal document approval.

Verify the metadata derivation against disposable Git repositories and the actual PDF, including the complete cover, running pages, page totals, hyperlinks and existing Tracey destinations. The documentation CI must fail on an incomplete or unreadable PDF. Review the rendered cover and representative interior pages when changing layout. The [software design](03-software-design.md) remains authoritative for build infrastructure and release gates.

(figure-placement)=

### Figure placement

The PDF build adapts ordinary, centered, single-image figures with a caption. Authors normally omit the width, height and scale options; explicitly authored dimensions remain supported as preferred sizes subject to safe fitting. Vector illustrations without an explicit size use the available line width; raster images are not enlarged by default. Preserve proportions and keep the caption at the normal text size. Measure the actual graphic and typeset caption in LaTeX, where the effective line width, page height, font and vertical spacing are known. The figure must fit the body of a page including its caption and spacing, without hardcoded paper dimensions or per-figure percentages.

For ordinary adaptive floats, prefer placement near their source, but permit a dedicated page (`htbp`) and retain LaTeX's normal float constraints so neighboring content can break safely. If the remaining page space can accommodate the figure with no more than a ten-percent additional reduction of the fitted graphic, the builder may reduce it to fit; otherwise retain the fitted size and let LaTeX place it. The threshold is a conservative layout heuristic, not a guarantee of diagram text readability or exact float placement. Extremely dense or tall diagrams may need editorial redesign. Keep figure numbers, captions and native destinations intact.

Other figure forms (including wrap figures, table cells, and complex or nested nonfloating structures) retain Sphinx's native layout and its existing `!htb` preference where applicable, following [HermesBaby product#1](https://github.com/hermesbaby/product/issues/1). HTML, source artwork, Tracey semantics and ordinary inline images remain unchanged. The adaptive policy is repository-local presentation infrastructure, a candidate for extraction into a reusable figure-layout extension after verification.

Verify compiled figures with wide and tall artwork, long captions, explicitly sized and small raster artwork, alternate page geometry, near-page-end placement and a following table. Check numbering and destinations as well as overfull boxes. Review the rendered binder, particularly the workflow illustration and neighboring activity table.

### Table layout

Use the full locally available text width for native PDF tables, even when their contents would fit in a narrower table. This aligns table edges with the surrounding document and gives text more room to wrap. Size automatically authored columns in proportion to their content rather than splitting the page equally; retain explicitly authored column-width proportions. Keep substantial tables pageable, with repeated headers, and retain the existing 18-row pagination threshold and also paginate smaller tables whose wrapped content is likely to exceed one page. Leave enough room before framed code listings to prevent cramped starts near a page boundary. Nested tables use their enclosing text width. The policy belongs to the LaTeX build hook, requires no additional Markdown annotations, and does not change HTML or Tracey's semantics.

Obtain the body geometry from the existing LaTeX configuration, rather than duplicating the paper format, margins or point size in the table optimizer. Run a small, isolated article-class TeX probe once per build with the configured paper, font, class options and geometry package settings. Use its text width, text height, font size, baseline spacing and table cell padding in the column-weight and wrapped-height estimates. The 18-row safeguard is independent of page format; the estimated-height trigger reserves a quarter of the normal body height for surrounding material. Sphinx still scales the column weights to the actual local line width. If the geometry cannot be measured (for example, in a LaTeX-only build without a TeX engine), preserve native proportions and the row-count safeguard while retaining full-width rendering. The probe models the configured article body, not the cover, arbitrary preamble overrides, or local changes of font and line width; text measurement remains heuristic.

Verification: cover alternate paper formats, asymmetric margins, landscape, custom sizes, changed font size, cached acquisition and unavailable geometry in addition to short and long automatically sized tables, explicitly sized columns, and the unchanged HTML path in the PDF layout tests. Check the generated column specifications and the rendered native table rules against the available text width; review representative short and multi-page tables for wrapping and page margins. Arbitrary raw LaTeX tables and tables embedded in figures are not native Sphinx tables and are outside this policy.
