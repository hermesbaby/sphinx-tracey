# Standards and assurance

Use an evidence-based, proportionate approach to engineering standards. Distinguish references selected for guidance, scoped normative assessment, demonstrable conformance, external certification and tool qualification. A reference selection or a declared trace is not itself proof of conformance. The applicability of a regulation or sector-specific standard depends on actual intended use and context. Detailed normative assessment requires authorized access to the applicable editions.

## Reference framework

```{figure} _figures/standards-framework.svg
:alt: Software life cycle and small-team profile provide the process framework; requirements, architecture, information items and testing provide discipline-specific guidance; quality and security apply across the activities.

Complementary roles of the selected references, not a normative hierarchy between publications.
```

A life-cycle model and an applicable small-entity profile can provide a process framework. Requirements engineering, architecture description, life-cycle information items and testing provide discipline-specific references. Quality, security and open-source supply-chain practices apply across activities. A project may choose references such as the ISO/IEC/IEEE software life-cycle, requirements, architecture and information-item standards, ISO/IEC 29110 small-entity guidance, ISO/IEC/IEEE 29119 testing, ISO/IEC 25010 quality, ISO/IEC 27001 and 27002 security, OpenChain license and security assurance, OpenSSF project security baseline and NIST SSDF. Identify the exact applicable edition, profile and revision in project tailoring. ISO/IEC/IEEE 15288 is relevant in a broader systems-engineering context. A selected security control is not evidence that an entire management system conforms.

## Assessment and traceability

For each selected normative provision, record the source and edition, clause identifier, applicability, rationale for tailoring or exclusion where permitted, project obligation, responsible activity, evidence, assessment result, reviewed revision and unresolved gap. Maintain evidence with the applicable change or release. A declared trace is not itself proof of conformance. Do not copy protected normative text into the public binder; use references and independently authored project obligations.

Distinguish assessed conformity, partial coverage, missing coverage, not applicable (with rationale) and not yet assessed. Record gaps as review findings or planned engineering work and apply the existing disposition and verification workflow. A conformance claim requires an identified scope and the assessment required by the relevant standard; tailoring does not permit arbitrary exclusion of mandatory provisions.

```{figure} _figures/standards-evidence.svg
:alt: Applicable provisions trace to project process obligations or product requirements, which trace to engineering records or verification scenarios and results, respectively. Both streams support a scoped assessment.

Different kinds of provisions need different evidence. The assessor evaluates evidence, not just the presence of links.
```

Illustrative artifact families include standard provisions, process obligations, quality objectives, requirements, verification scenarios, evidence and conformance assessments. Distinguish the engineering fact from its trace and evaluation. Use actual verified capabilities when introducing live examples.

A project may progress from standards-aligned (selected editions, applicability and gap assessment), to demonstrable conformance (permitted tailoring, evidence and independent scoped assessment), to qualification-ready (version-specific supplier evidence for users). These maturity descriptions are not standardized capability ratings. A change affecting approved product behavior or release acceptance requires the ordinary scope agreement and development workflow.

## Tool assurance

The consequence of a tool error depends on intended use, influence on engineering decisions, detection mechanisms, and regulatory or contractual obligations. Evaluate failure consequences, candidate controls and residual risks in context. Independently validate expected outcomes and actual reports in supported environments, rather than relying solely on the tool under assessment. Maintain independent positive, negative, boundary and regression results; use external checks where appropriate. Separate declared traceability from observed execution.

```{figure} _figures/tool-assurance-boundary.svg
:alt: The project provides versioned software, independently checked verification evidence and documented limitations; the user's own intended use, impact and controls determine its validation or qualification decision.

Supplier evidence supports, but does not replace, the user's context-specific tool assurance decision.
```

### Version-specific assurance information

The following is a supplier evidence target, not a claim that every tool already provides it:

- Tool identification, release version, source commit, relevant configuration and dependencies.
- Intended functionality, supported input and output formats, compatible environments and known limitations.
- Approved requirements, architecture, documented risks and associated verification scenarios.
- Executed verification results and independent checks, with environment and test-data identity.
- Known defects, dispositions, residual limitations and changes since the prior release.
- Software supply chain information, artifact provenance and checksums, and available security and license assessments.

Evidence should be reproducible and attributable to an exact release. Review its sufficiency for the stated scope; explicit unresolved findings remain visible. Release acceptance follows the existing documented gates until additional obligations have been agreed.

### Regulated engineering

In automotive or functional safety contexts, a user may need to evaluate the consequences of tool malfunction and its detection, and establish sufficient confidence in the tool for the defined use. In medical device quality management contexts, a user may need to validate software used within its quality system or controlled processes in proportion to its risk. The choice of applicable provisions, classification, controls and evidence is the user's responsibility.
