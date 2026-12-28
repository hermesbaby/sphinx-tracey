# Quality management

**DR;TL:** Product quality is an explicit engineering concern, not a by-product of passing tests. ISO/IEC 25010:2023 provides the reference model for quality objectives. Tracey prioritizes the integrity and trustworthiness of engineering information.

## Quality objectives

Tracey must not create a false sense of completeness, consistency or verification. A reported link is not evidence that the underlying engineering proposition is true. When analysis is incomplete, ambiguous or invalid, the user needs enough information to determine whether the result can be relied upon.

The table maps the nine characteristics of the [ISO/IEC 25010:2023 product quality model](https://www.iso.org/standard/25010) to the project's proposed quality emphasis. Priorities, interpretations and candidate evidence below are project-specific, not ratings defined by ISO. They are inputs to requirements refinement rather than new numerical acceptance limits.

| Characteristic         | Priority | Tracey quality objective and candidate evidence                                       |
| ---------------------- | -------- | ------------------------------------------------------------------------------------- |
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

```{figure} _figures/quality-evidence-cycle.svg
:alt: Quality objectives guide measurable requirements and independent verification; results are reviewed and either accepted within scope or corrective actions feed back into the objectives and requirements.

Quality objectives become actionable through agreed requirements, independent evidence and corrective action.
```

## From quality objective to evidence

For each material objective, identify the affected stakeholder, operating conditions, measurable acceptance criteria, verification method, applicable configuration and evidence. Derive new product requirements through the existing approval workflow rather than silently converting objectives into release obligations.

Candidate indicators include:

- Agreement of extracted artifacts and relationships with independently specified expected results, including false positive and false negative cases.
- Determinism of relevant model content for equivalent inputs and configuration, accounting for explicitly variable provenance.
- Diagnostic coverage of ambiguity, partial analysis and unsupported inputs.
- Requirement-to-test coverage, execution results, and independently reviewed findings, interpreted together.
- Supported platform and output-builder coverage, reproducibility of documented examples, and checked rendered output.
- Elapsed processing time, peak memory and model size on named, versioned reference workloads.
- Dependency vulnerabilities, license findings, and disposition of product-relevant security issues.

No universal line-coverage percentage, performance limit or severity threshold is introduced by this document. Establish those criteria with the product owner using representative workloads and risk. Metrics are evidence for a decision, not a substitute for one.

## Quality management in the workflow

Use the [development methodology](00-c-development-methodology.md) and its Definition of Done to assess impacted requirements, design, tests, documentation and verification. The dedicated [review register](99-review-findings.md) records issues and closure evidence; the [continuation ledger](06-continuation.md) records gate status and planned work. These are maintained within the same controlled repository rather than duplicated in a parallel quality system.

For security and open-source supply chain assurance, assess the practices identified in the [standards framework](00-a-standards-and-conformance.md). Candidate improvements include dependency inventory and license review, vulnerability reporting and remediation policy, restricted CI permissions, controlled release credentials, and verifiable artifact provenance. Record their status and assess gaps; their appearance here does not assert implementation.

Apply risk-based review and independent fixtures to high-consequence behavior. Review quality objectives and remaining risks when the intended use changes, significant defects emerge, or a release is evaluated. A passing quality gate establishes only that its specified checks passed for the identified revision and environment.

This quality model is a project-specific approach to engineering quality, not an ISO 9001 or ISO 13485 quality management certification claim.
