# Tracey engineering tailoring

**DR;TL:** Tracey applies the common engineering baseline while retaining its own product obligations, exact standards selection, assurance evidence, development infrastructure and presentation rules.

^TAIL-001 Tracey applies the shared [Engineering Handbook](https://hermesbaby.github.io/engineering-handbook/) at the [reviewed source revision](https://github.com/hermesbaby/engineering-handbook/blob/2bdfe525d0de7e096bd5459f3bec23cef6c7333d/docs/index.md), using the immutable [inventory revision](https://github.com/hermesbaby/engineering-handbook/commit/f3e1b2242b5b064d6ec4f6b16de9f59bf73a6cf5). See HB-001, HB-002, HB-003 and HB-004 for the shared development workflow, dogfooding, writing conventions and Initial Assessment. This tailoring preserves all product obligations, acceptance thresholds, approval states and release scope. The original source baseline, mapping and verification evidence are in the [creation plan](../06-evolution/04-engineering-history/01-engineering-handbook-creation.md).

(standards-and-conformance)=

## Standards and conformance

**DR;TL:** Tracey's own development follows an evidence-based, proportionate approach to software engineering standards. The project aims for demonstrable conformance to a deliberately selected and tailored profile, not external certification. This is separate from the standards that users apply to their products.

### Purpose and boundaries

Tracey is a general-purpose engineering documentation and traceability tool. Its development practices should offer a credible example of rigorous, lightweight software engineering with Git, docs-as-code and automated verification. The standards selection does not impose an engineering methodology on users or restrict the tool to a particular industry.

This tailoring records the intended adoption and assessment strategy. See the [common reference framework](https://hermesbaby.github.io/engineering-handbook/03-standards.html). It is not a declaration of conformance, a completed normative assessment, or an expansion of the Release 1 functional scope. The published descriptions of the standards establish their relevance; detailed assessments require authorized access to the applicable normative editions.

### Selected reference framework

| Reference          | Subject                       | Intended adoption                                      |
| :----------------- | :---------------------------- | :----------------------------------------------------- |
| [ISO 12207]        | Software life cycle           | Tailor life cycle processes to the project.            |
| [ISO 29110]        | Very small entities           | Assess the applicable software Basic profile.          |
| [ISO 29148]        | Requirements engineering      | Assess requirements and their management.              |
| [ISO 42010]        | Architecture description      | Assess architecture descriptions and viewpoints.       |
| [ISO 15289]        | Life cycle information items  | Assess binder content, not prescribed file boundaries. |
| [ISO 29119]        | Software testing              | Assess test processes, documentation and techniques.   |
| [ISO 25010]        | Product quality               | Adopt the quality model for quality requirements.      |
| [ISO 27001]        | Information security          | Select applicable risk-based ISMS control practices.   |
| [ISO 5230]         | Open-source license assurance | Assess license compliance practices.                   |
| [ISO 18974]        | Open-source security          | Assess security assurance practices.                   |
| [OpenSSF Baseline] | Open-source project security  | Progressively assess maturity-appropriate controls.    |
| [NIST SSDF]        | Secure development            | Select practices that complement the life cycle model. |

The short names in the table identify the following references and edition baselines:

- [ISO 12207]: ISO/IEC/IEEE 12207:2026.
- [ISO 29110]: ISO/IEC 29110 series, including ISO/IEC 29110-5-1-2:2025 guidance for the software Basic profile; identify its applicable profile specification before asserting conformance.
- [ISO 29148]: ISO/IEC/IEEE 29148:2018.
- [ISO 42010]: ISO/IEC/IEEE 42010:2022.
- [ISO 15289]: ISO/IEC/IEEE 15289:2019.
- [ISO 29119]: ISO/IEC/IEEE 29119 series, initially Parts 2, 3 and 4 (2021 editions).
- [ISO 25010]: ISO/IEC 25010:2023.
- [ISO 27001]: ISO/IEC 27001:2022, including applicable amendments; select relevant controls with reference to ISO/IEC 27002:2022.
- [ISO 5230]: ISO/IEC 5230:2020.
- [ISO 18974]: ISO/IEC 18974:2023.
- [OpenSSF Baseline]: Open Source Project Security Baseline; record the exact revision and maturity level when assessing.
- [NIST SSDF]: NIST SP 800-218, version 1.1.

ISO/IEC/IEEE 15288:2023 is a complementary reference for systems engineering and users' system-level contexts. The project's primary life cycle reference is the software-specific ISO/IEC/IEEE 12207. ISO 9001 and ISO/IEC 27001 organization-level management-system certification are not current project objectives. A selected security control is not evidence that an entire information security management system conforms.

### Applicability to regulated domains

| Reference                  | Intended relevance to Tracey                                                   |
| :------------------------- | :----------------------------------------------------------------------------- |
| MDR, ISO 13485             | Customer quality system and tool-validation context; not device certification. |
| ISO 14971                  | Customer risk traceability; selected risk-based thinking for the project.      |
| IEC 62304                  | Customer medical device software life cycle; not Tracey's intended purpose.    |
| Automotive SPICE 4.1       | Engineering practices and customer process-assessment evidence.                |
| ISO 26262, IEC 61508       | Customer functional safety and software tool confidence considerations.        |
| ISO/SAE 21434              | Customer automotive cybersecurity; selected security practices.                |

The applicability of any regulation or sector-specific standard depends on the user's actual intended use and context. Tracey does not certify a user's product, establish the sufficiency of evidence, or remove the user's responsibility for tool validation or qualification. See [tool assurance](01-engineering-tailoring.md#tool-assurance).

### Initial mapping and assessment plan

The following mapping is a starting point for the gap analysis. It identifies relevant existing practices, not verified coverage of individual normative provisions.

| Engineering area        | Existing binder or repository evidence                                                                                   | Assessment reference         |
| :---------------------- | :----------------------------------------------------------------------------------------------------------------------- | :--------------------------- |
| Life cycle and planning | [Methodology][handbook-methodology], [issues](https://github.com/hermesbaby/sphinx-tracey/issues)                        | 12207, 29110                 |
| Requirements            | [Software requirements](../03-specification/02-software-requirements.md) and acceptance criteria                         | 29148                        |
| Architecture and design | [Architecture and design](../03-specification/03-software-design/index.md), decisions and rationale                      | 42010                        |
| Testing                 | [Test specification](../04-verification-and-assurance/02-test-specification.md), executable tests and CI                 | 29119                        |
| Information items       | Version-controlled binder, user guide, test evidence and decision records                                                | 15289                        |
| Quality characteristics | [Quality management](01-engineering-tailoring.md#quality-management)                                                     | 25010                        |
| Improvement             | [Review findings](https://github.com/hermesbaby/sphinx-tracey/issues?q=label%3Afinding), corrective actions and feedback | 12207, 29110                 |
| Secure development      | Dependency locks, CI controls and release gates                                                                          | 27001, 18974, Baseline, SSDF |
| License compliance      | Project license and dependency metadata                                                                                  | 5230                         |

### Traceability of conformance

The project's own binder is a candidate for dogfooding standards traceability. Illustrative item families include standard provisions, process obligations, quality objectives, requirements, verification scenarios, evidence and conformance assessments. This model is a proposal for a project-specific vocabulary, not a change to Tracey's built-in vocabulary or an assumption that configurable vocabulary support has been release-accepted. Preserve existing item identities and use actual verified capabilities when introducing live examples.

### Adoption roadmap

1. **Standards-aligned:** document selected editions, applicability and candidate mappings; acquire authorized normative texts and assess gaps.
2. **Demonstrable conformance:** close applicable gaps, document permitted tailoring, maintain evidence and independently review the scoped assessment.
3. **Qualification-ready:** provide version-specific tool assurance evidence that users can reuse in their own qualification or validation.

The long-term aim is the second level; the third is a strategic differentiator. These project maturity descriptions are not standardized capability ratings. External certification is not initially pursued. Any new obligation affecting product behavior or release acceptance follows the [development methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html) and requires agreement on scope.

[ISO 12207]: https://www.iso.org/standard/90219.html
[ISO 29110]: https://www.iso.org/standard/82669.html
[ISO 29148]: https://www.iso.org/standard/72089.html
[ISO 42010]: https://www.iso.org/standard/74393.html
[ISO 15289]: https://standards.ieee.org/ieee/15289/7196/
[ISO 29119]: https://www.iso.org/standard/79428.html
[ISO 25010]: https://www.iso.org/standard/25010
[ISO 27001]: https://www.iso.org/standard/27001
[ISO 5230]: https://www.iso.org/standard/81039.html
[ISO 18974]: https://www.iso.org/standard/86450.html
[OpenSSF Baseline]: https://openssf.org/projects/osps-baseline/
[NIST SSDF]: https://csrc.nist.gov/pubs/sp/800/218/final

(quality-management)=

## Quality management

**DR;TL:** Product quality is an explicit engineering concern, not a by-product of passing tests. ISO/IEC 25010:2023 provides the reference model for quality objectives. Tracey prioritizes the integrity and trustworthiness of engineering information.

### Quality objectives

Tracey must not create a false sense of completeness, consistency or verification. A reported link is not evidence that the underlying engineering proposition is true. When analysis is incomplete, ambiguous or invalid, the user needs enough information to determine whether the result can be relied upon.

The table maps the nine characteristics of the [ISO/IEC 25010:2023 product quality model](https://www.iso.org/standard/25010) to the project's proposed quality emphasis. Priorities, interpretations and candidate evidence below are project-specific, not ratings defined by ISO. They are inputs to requirements refinement rather than new numerical acceptance limits.

| Characteristic         | Priority | Tracey quality objective and candidate evidence                                       |
| :--------------------- | :------: | :------------------------------------------------------------------------------------ |
| Functional suitability | Critical | Correct and complete results within the specified scope; independent expected models. |
| Reliability            | Critical | Deterministic analysis, explicit failures, safe recovery; repeat and fault tests.     |
| Maintainability        | Critical | Modular semantic core and adapters; design review and regression tests.               |
| Security               | High     | Safe input and dependency processing; security review and scanning.                   |
| Compatibility          | High     | Supported Sphinx, MyST, builders and formats; compatibility matrix.                   |
| Interaction capability | High     | Understandable authoring and diagnostics; executable guide examples.                  |
| Flexibility            | High     | Extensible semantics and supported deployment contexts; representative fixtures.      |
| Performance efficiency | High     | Practical time and memory use on representative repositories; benchmarks.             |
| Safety                 | Indirect | Avoid misleading engineering assurance information; tool risk analysis.               |

Safety here concerns the downstream consequences of the engineering tool's output, not a claim that Tracey is a safety-related product or implements a safety function.

Candidate indicators include:

- Agreement of extracted items and relationships with independently specified expected results, including false positive and false negative cases.
- Determinism of relevant model content for equivalent inputs and configuration, accounting for explicitly variable provenance.
- Diagnostic coverage of ambiguity, partial analysis and unsupported inputs.
- Requirement-to-test coverage, execution results, and independently reviewed findings, interpreted together.
- Supported platform and output-builder coverage, reproducibility of documented examples, and checked rendered output.
- Elapsed processing time, peak memory and model size on named, versioned reference workloads.
- Dependency vulnerabilities, license findings, and disposition of product-relevant security issues.

No universal line-coverage percentage, performance limit or severity threshold is introduced by this document. Establish those criteria with the product owner using representative workloads and risk. Metrics are evidence for a decision, not a substitute for one.

### Quality management in the workflow

For Tracey's own development, supplement the common Initial Assessment by inspecting the applicable numbered binder chapters, the open issues and review findings, the pinned Handbook source and inventory, current Git branches and integration candidates, and applicable CI and actual-rendering evidence. Check for concurrent changes and reconcile the reported status with observed behavior, tests and exact revision evidence. A discrepant baseline is not authority to change approved product behavior. Confirm release authorization separately from engineering acceptance.

Use the [development methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html) and its Initial Assessment, Definition of Ready and Definition of Done to assess impacted requirements, design, tests, documentation and verification. [Progress and records](#progress-and-records) defines where findings, planned work and evidence are recorded.

For security and open-source supply chain assurance, assess the practices identified in the [standards framework](01-engineering-tailoring.md#standards-and-conformance). Candidate improvements include dependency inventory and license review, vulnerability reporting and remediation policy, restricted CI permissions, controlled release credentials, and verifiable artifact provenance. Record their status and assess gaps; their appearance here does not assert implementation.

This quality model is a project-specific approach to engineering quality, not an ISO 9001 or ISO 13485 quality management certification claim.

(tool-assurance)=

## Tool assurance

**DR;TL:** Tracey is a general-purpose engineering tool. The project aims to make version-specific evidence available for customers' own validation and qualification, without claiming that the tool is qualified for every intended use or that its outputs certify another product.

### Intended use and limitations

Tracey derives engineering item identities, source scopes, declared relationships, diagnostics and traceability views from the supported source material. Its outputs support engineering review, analysis and quality gates. The software requirements and user guide define the actual supported behavior; planned features are not assurance evidence.

Tracey does not determine the technical truth of a requirement, correctness of a design, adequacy of a test, completeness of unstated engineering needs or regulatory conformity. A test relationship does not establish that the test was executed or passed. A successful build alone does not demonstrate that every intended engineering item was included in the analysis.

The consequence of a tool error depends on how its output is used. A missing link in an exploratory view and an incorrectly passing release gate may have very different consequences. Users determine their intended use, tool impact, verification arrangements and applicable regulatory or contractual obligations.

### Loud and silent failures

An unresolved identifier can produce a diagnostic and stop a strict build. An otherwise readable sentence using an unrecognized relationship phrase may resolve its generic reference without establishing a typed edge. The build may pass even though a required verification relationship is absent. A green build means the tool reported no failing condition; it does not prove the tool observed every intended item or relationship.

~~~{figure} ../_figures/auditor-loud_and_silent.drawio.svg
:alt: An unresolved identifier stops a strict build, whereas an unrecognized relationship phrase may pass and lose typed coverage.

A missing typed relationship can be detected by an independently specified coverage gate.
~~~

Require explicit quality criteria and representative negative controls independently of ordinary successful build execution. The user guide demonstrates how to configure a coverage gate. Do not equate complete declared relationships with test execution, adequacy of the test or approval.

~~~{figure} ../_figures/auditor-who_does_what.drawio.svg
:alt: Git tracks changes, Tracey derives declared relationships, the quality management system controls evidence of approval and people evaluate truth and adequacy.

Complementary responsibilities in docs-as-code and regulated engineering.
~~~

The same assurance criteria apply to engineering information written by humans and AI agents. Tracey's deterministic analysis is independent of AI interpretation; it does not decide the truth or adequacy of AI-generated information. The illustrations are attributed in the [stakeholder specification](../03-specification/01-stakeholder-requirements.md).

### Representative tool failure modes

| Potential failure                  | Potential consequence                           | Candidate assurance measure                           |
| :--------------------------------- | :---------------------------------------------- | :---------------------------------------------------- |
| Missing item or relationship       | Incomplete trace graph appears sufficient.      | Independent scope and completeness fixtures.          |
| Incorrect or inverted relationship | Incorrect verification or dependency inference. | Direction, vocabulary and negative fixtures.          |
| Incorrect source provenance        | Evidence attributed to the wrong baseline.      | Independent source and revision checks.               |
| False passing quality gate         | Unjustified release or review acceptance.       | Expected failing cases and exit-code verification.    |
| Stale or incomplete inventory      | Analysis omits current or external evidence.    | Provenance, freshness and conflict checks.            |
| Unintended source modification     | Authored requirements or evidence are changed.  | Isolated allocation and exact source-diff tests.      |
| Misleading rendered view           | Reader misunderstands relationships or status.  | Inspect actual rendered outputs and independent data. |
| Unsafe inputs or dependencies      | Analysis integrity or availability compromised. | Threat review and supply chain assurance.             |

This is an illustrative failure-mode inventory, not a completed risk analysis or a list of known defects. Evaluate consequences, controls and residual risks in context. Record actual project risks and decisions in the [software design](../03-specification/03-software-design/index.md) and findings as [issues](https://github.com/hermesbaby/sphinx-tracey/issues).

### Independent assurance and dogfooding

Dogfooding exercises the real documentation workflow and exposes integration and usability defects. It is not sufficient as the sole oracle for Tracey: a defect in the extraction or analysis engine could also affect the project's own reports.

Maintain independent expected results for positive, negative, boundary and regression cases. Exercise the candidate tool in supported environments, verify actual reports and output, and preserve the distinction between declared traceability and observed test execution. Use external checks where appropriate, for example independently validating source ranges or interchange data. See the [development methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html) and [test specification](../04-verification-and-assurance/02-test-specification.md).

See the [shared supplier evidence target](https://hermesbaby.github.io/engineering-handbook/03-standards.html); for Tracey this remains a future release evidence target, not a claim that every element is already available. Release acceptance follows existing documented gates until additional obligations have been agreed.

Tracey's aim is to facilitate those activities with auditable information, not prescribe a universal tool confidence level or medical device classification, offer certification, or guarantee suitability for an individual safety-critical workflow. This complements the [standards adoption roadmap](01-engineering-tailoring.md#standards-and-conformance).

## Development methodology and technology

(directive-dogfooding)=

### Directive dogfooding

For every new or materially changed Tracey directive, use the directive for a meaningful live purpose in this project's own specification or user guide as part of the same development increment. A fenced syntax example alone does not count: an actual invocation must be processed by the candidate extension. Prefer a real view of the binder's requirements, decisions, risks or tests rather than introducing artificial items solely to exercise a feature. Document the intended output and verify the actual rendered result, links, filtering and relevant options in strict HTML and compiled PDF with both Tracey and Filetree. For an explicitly builder-specific directive, verify the supported builder's result and the specified behavior (for example omission) in other builders.

Independent positive, negative, boundary and regression fixtures remain mandatory. Dogfooding supplements them, exercises the real documentation workflow and catches integration and presentation failures; it must not create artificial authored traces from generated output. Make the actual documentation invocation and verification evidence part of the same reviewed increment before merging.

### Executable user-documentation examples

Keep tutorials, how-to tasks and the structural reference grounded in the actual user interface. Extract copyable examples directly from the maintained guide/reference into disposable Sphinx projects and verify their observable results, including generated hyperlinks, items, scope, occurrence ownership, relationships, diagnostics and allocation edits where relevant. Check the vocabulary and diagnostic reference against the implementation instead of relying on manually synchronized lists. Keep negative examples and limitations explicit; do not make a documented command appear to work by weakening a test or silently changing the example semantics.

These executable examples complement rather than replace independent behavioral tests and live binder dogfooding. The reference catalog records the expected structural kind, extent and owned references for each positive scope-conformance witness. Keep those documented inputs and their independent oracles synchronized when refining the conformance suite. Planned capabilities are issues; the guide does not demonstrate them as implemented.

### Additional obligations and integration

Keep the semantic core independent of source adapters, rendering and infrastructure. Check actual Sphinx HTML and compiled PDF destinations where relevant, not just successful compilation; use independent fixtures alongside dogfooding. Record feasibility evidence in [technical feasibility](../04-verification-and-assurance/03-technical-feasibility/index.md), including exact dependency versions, platform, input fixtures, commands and observed outputs.

In addition to the shared Definition of Done, ensure each new or materially changed Tracey directive has a meaningful live invocation in the project documentation, with expected behavior verified in supported and other builders as applicable.

Use the pull-request workflow. The repository's CONTRIBUTING.md provides commands, Markdown and Python source conventions, lint/format rules and narrow exclusion policy; the [software design](../03-specification/03-software-design/index.md) specifies infrastructure, ChronVer and release gates.

For Tracey's own dogfood documentation, wording and structural changes can affect recognized occurrences and typed edges even when the prose appears equivalent. The [writing conventions](https://hermesbaby.github.io/engineering-handbook/04-conventions.html) require comparison of both meanings and trace models. The [common methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html) applies without other deviations. Select the writing references and modal conventions in the common conventions chapter without asserting conformance to those publications.

(progress-and-records)=

### Progress and records

The binder contains no progress information. The [writing conventions](https://hermesbaby.github.io/engineering-handbook/04-conventions.html) contain the general rules, and the [playbooks](https://hermesbaby.github.io/engineering-handbook/06-playbooks/index.html) contain the reviewer's checklist. For Tracey:

| Information                        | Place                                                                                                                  |
| :--------------------------------- | :--------------------------------------------------------------------------------------------------------------------- |
| Work that fits in one pull request | The pull request; no issue is necessary.                                                                               |
| Larger work or an open decision    | [Issue](https://github.com/hermesbaby/sphinx-tracey/issues). Bundle small related tasks in one issue with a checklist. |
| Review finding                     | Issue with the label `finding`; name the affected items, for example REQ-056.                                          |
| Decision with its reasons          | Architectural decision (ADR) in the software design.                                                                   |
| Evidence for a change              | Description of the pull request, with the revision and the CI runs.                                                    |
| Evidence for a release             | Issue with the label `gate`.                                                                                           |

Tracey does not check item references in issues. The verified relationship is the one between the test and the requirement.

### Technology selection

Tracey uses Python, Typer, Sphinx/MyST, Filetree and locked tooling described in CONTRIBUTING.md and the design. Native subprocess and integration tests on Linux and Windows cover CLI behavior; BATS is not selected for Tracey's Python CLI at this stage. The Bash TinyTeX setup script remains a candidate for targeted shell tests if release preparation establishes an actual uncovered contract. See the [BATS applicability assessment](../06-evolution/04-engineering-history/01-engineering-handbook-creation.md) and [common technology profiles](https://hermesbaby.github.io/engineering-handbook/05-technology-profiles/index.html).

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

Verify the metadata derivation against disposable Git repositories and the actual PDF, including the complete cover, running pages, page totals, hyperlinks and existing Tracey destinations. The documentation CI must fail on an incomplete or unreadable PDF. Review the rendered cover and representative interior pages when changing layout. The [software design](../03-specification/03-software-design/index.md) remains authoritative for build infrastructure and release gates.

(decorative-icons)=

### Decorative icons

The binder uses named [Lucide](https://lucide.dev/) icons as decoration, for example in the reading paths of the landing page. A local Sphinx extension in `docs/_extensions/sphinx_icons/` renders them from a pinned, verified distribution. It is documentation infrastructure with a separate specification and separate tests; the Tracey package does not depend on it. An icon never replaces a word or a status. Do not place an icon directly before a relationship phrase or in a typed table column, because Tracey accepts only complete declarations there.

Lucide icons are copyright of the Lucide Icons contributors and of Cole Bemis (Feather), under the ISC and MIT licenses. The published HTML contains the complete license text next to the icons.

(figure-placement)=

### Figure placement

The PDF build adapts ordinary, centered, single-image figures with a caption. Authors normally omit the width, height and scale options; explicitly authored dimensions remain supported as preferred sizes subject to safe fitting. Vector illustrations without an explicit size use the available line width; raster images are not enlarged by default. Preserve proportions and keep the caption at the normal text size. Measure the actual graphic and typeset caption in LaTeX, where the effective line width, page height, font and vertical spacing are known. The figure must fit the body of a page including its caption and spacing, without hardcoded paper dimensions or per-figure percentages.

For ordinary adaptive floats, prefer placement near their source, but permit a dedicated page (`htbp`) and retain LaTeX's normal float constraints so neighboring content can break safely. If the remaining page space can accommodate the figure with no more than a ten-percent additional reduction of the fitted graphic, the builder may reduce it to fit; otherwise retain the fitted size and let LaTeX place it. The threshold is a conservative layout heuristic, not a guarantee of diagram text readability or exact float placement. Extremely dense or tall diagrams may need editorial redesign. Keep figure numbers, captions and native destinations intact.

Other figure forms (including wrap figures, table cells, and complex or nested nonfloating structures) retain Sphinx's native layout and its existing `!htb` preference where applicable, following [HermesBaby product#1](https://github.com/hermesbaby/product/issues/1). HTML, source artwork, Tracey semantics and ordinary inline images remain unchanged. The adaptive policy is repository-local presentation infrastructure, a candidate for extraction into a reusable figure-layout extension after verification.

Verify compiled figures with wide and tall artwork, long captions, explicitly sized and small raster artwork, alternate page geometry, near-page-end placement and a following table. Check numbering and destinations as well as overfull boxes. Review the rendered binder, particularly the workflow illustration and neighboring activity table.

### Table layout

Use the full locally available text width for native PDF tables, even when their contents would fit in a narrower table. This aligns table edges with the surrounding document and gives text more room to wrap. Size automatically authored columns in proportion to their content rather than splitting the page equally; retain explicitly authored column-width proportions. Keep substantial tables pageable, with repeated headers, and retain the existing 18-row pagination threshold and also paginate smaller tables whose wrapped content is likely to exceed one page. Leave enough room before framed code listings to prevent cramped starts near a page boundary. Nested tables use their enclosing text width. The policy belongs to the LaTeX build hook, requires no additional Markdown annotations, and does not change HTML or Tracey's semantics.

Framed listings may continue on the next page and stay within the page height at every position. `docs/_pdf/listing-breaks.sty` corrects the page split of the LaTeX package framed.sty for this purpose. It stops the build if the installed package does not contain the expected code. A test breaks listings at many positions and uses the uncorrected package as a negative control.

Obtain the body geometry from the existing LaTeX configuration, rather than duplicating the paper format, margins or point size in the table optimizer. Run a small, isolated article-class TeX probe once per build with the configured paper, font, class options and geometry package settings. Use its text width, text height, font size, baseline spacing and table cell padding in the column-weight and wrapped-height estimates. The 18-row safeguard is independent of page format; the estimated-height trigger reserves a quarter of the normal body height for surrounding material. Sphinx still scales the column weights to the actual local line width. If the geometry cannot be measured (for example, in a LaTeX-only build without a TeX engine), preserve native proportions and the row-count safeguard while retaining full-width rendering. The probe models the configured article body, not the cover, arbitrary preamble overrides, or local changes of font and line width; text measurement remains heuristic.

Verification: cover alternate paper formats, asymmetric margins, landscape, custom sizes, changed font size, cached acquisition and unavailable geometry in addition to short and long automatically sized tables, explicitly sized columns, and the unchanged HTML path in the PDF layout tests. Check the generated column specifications and the rendered native table rules against the available text width; review representative short and multi-page tables for wrapping and page margins. Arbitrary raw LaTeX tables and tables embedded in figures are not native Sphinx tables and are outside this policy.

[handbook-methodology]: https://hermesbaby.github.io/engineering-handbook/02-methodology.html
