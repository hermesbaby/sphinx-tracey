# Tool assurance

**DR;TL:** Tracey is a general-purpose engineering tool. The project aims to make version-specific evidence available for customers' own validation and qualification, without claiming that the tool is qualified for every intended use or that its outputs certify another product.

## Intended use and limitations

Tracey derives engineering artifact identities, source scopes, declared relationships, diagnostics and traceability views from the supported source material. Its outputs support engineering review, analysis and quality gates. The software requirements and user guide define the actual supported behavior; planned features are not assurance evidence.

Tracey does not determine the technical truth of a requirement, correctness of a design, adequacy of a test, completeness of unstated engineering needs or regulatory conformity. A test relationship does not establish that the test was executed or passed. A successful build alone does not demonstrate that every intended engineering artifact was included in the analysis.

The consequence of a tool error depends on how its output is used. A missing link in an exploratory view and an incorrectly passing release gate may have very different consequences. Users determine their intended use, tool impact, verification arrangements and applicable regulatory or contractual obligations.

## Representative tool failure modes

| Potential failure                  | Potential consequence                           | Candidate assurance measure                           |
| ---------------------------------- | ----------------------------------------------- | ----------------------------------------------------- |
| Missing artifact or relationship   | Incomplete trace graph appears sufficient.      | Independent scope and completeness fixtures.          |
| Incorrect or inverted relationship | Incorrect verification or dependency inference. | Direction, vocabulary and negative fixtures.          |
| Incorrect source provenance        | Evidence attributed to the wrong baseline.      | Independent source and revision checks.               |
| False passing quality gate         | Unjustified release or review acceptance.       | Expected failing cases and exit-code verification.    |
| Stale or incomplete inventory      | Analysis omits current or external evidence.    | Provenance, freshness and conflict checks.            |
| Unintended source modification     | Authored requirements or evidence are changed.  | Isolated allocation and exact source-diff tests.      |
| Misleading rendered view           | Reader misunderstands relationships or status.  | Inspect actual rendered outputs and independent data. |
| Unsafe inputs or dependencies      | Analysis integrity or availability compromised. | Threat review and supply chain assurance.             |

This is an illustrative failure-mode inventory, not a completed risk analysis or a list of known defects. Evaluate consequences, controls and residual risks in context. Record actual project risks and decisions in the [software design](03-software-design.md) and issues in the [review register](99-review-findings.md).

## Independent assurance and dogfooding

Dogfooding exercises the real documentation workflow and exposes integration and usability defects. It is not sufficient as the sole oracle for Tracey: a defect in the extraction or analysis engine could also affect the project's own reports.

```{figure} _figures/tool-assurance-boundary.svg
:alt: The project provides versioned software, independently checked verification evidence and documented limitations; the user's own intended use, impact and controls determine its validation or qualification decision.

Supplier evidence supports, but does not replace, the user's context-specific tool assurance decision.
```

Maintain independent expected results for positive, negative, boundary and regression cases. Exercise the candidate tool in supported environments, verify actual reports and output, and preserve the distinction between declared traceability and observed test execution. Use external checks where appropriate, for example independently validating source ranges or interchange data. See the [development methodology](00-c-development-methodology.md) and [test specification](04-software-test-specification.md).

## Version-specific assurance information

The following is a target for future release evidence, not a claim that every element is already available:

- Tool identification, release version, source commit, relevant configuration and dependencies.
- Intended functionality, supported input and output formats, compatible environments and known limitations.
- Approved requirements, architecture, documented risks and associated verification scenarios.
- Executed verification results and independent checks, with environment and test-data identity.
- Known defects, dispositions, residual limitations and changes since the prior release.
- Software supply chain information, artifact provenance and checksums, and available security and license assessments.

Evidence should be reproducible and attributable to an exact release. Review its sufficiency for the stated scope; explicit unresolved findings remain visible. Release acceptance follows the existing documented gates until additional obligations have been agreed.

## Use in regulated engineering

In automotive or functional safety contexts, a user may need to evaluate the consequences of tool malfunction and its detection, and establish sufficient confidence in the tool for the defined use. In medical device quality management contexts, a user may need to validate software used within its quality system or controlled processes in proportion to its risk. The choice of applicable provisions, classification, controls and evidence is the user's responsibility.

Tracey's aim is to facilitate those activities with auditable information, not prescribe a universal tool confidence level or medical device classification, offer certification, or guarantee suitability for an individual safety-critical workflow. This complements the [standards adoption roadmap](00-a-standards-and-conformance.md).
