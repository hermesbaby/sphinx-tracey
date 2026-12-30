# sphinx-tracey

~~~{eval-rst}
.. raw:: html

   <p><strong><a href="sphinx-tracey.pdf">Download the complete software specification (PDF)</a></strong></p>
~~~

Pronounced *“Sphinx, trace why!”*

**Trace what. Understand why.**

The name reflects the purpose of engineering traceability: follow the relationships between items to understand why a requirement exists, why a design decision was made, or why a test is necessary. Traceability should be a natural part of writing engineering documentation, not a separate bureaucratic exercise.

## Why sphinx-tracey?

Your engineering documentation lives in Git. Every change is traceable, reviews are recorded, and the documentation is published automatically.

But can you determine which stakeholder need gave rise to a requirement, which design decision addresses it, and which test verifies it? Can you detect a missing relationship before an auditor does?

Git understands files and lines. Engineers reason about needs, requirements, decisions, risks and evidence.

**sphinx-tracey bridges this gap — without sacrificing the readability of naturally authored engineering documentation.** The document remains the source of truth; traceability becomes a derived, navigable and machine-analyzable representation.

~~~{figure} _figures/auditor-text_to_graph.drawio.svg
:alt: Ordinary Markdown feeds the Sphinx build and yields a readable document, trace matrix and machine-readable data.

The document is authoritative; engineering items and relationships are derived. Adapted from [Docs-as-Code Meets the Auditor](https://github.com/basejumpa/basejumpa.github.io/blob/ab99fb2876fe3362aa4c3d0bdb405c405985e8dc/docs/blog/2026-12-Docs-As-Code-Meets-The-Auditor/index.md), Alex Mann-Wahrenberg, CC BY-SA 4.0.
~~~

Modern engineering documentation is increasingly authored, reviewed and maintained by both human engineers and AI agents. Both benefit from a common, openly accessible source of engineering knowledge, explicit relationships and deterministic quality checks.

**Human-readable. AI-accessible. Machine-verifiable.**

(project-philosophy)=

## Philosophy of sphinx-tracey

- Natural-language documentation
- Minimal configuration for ordinary usage
- Flexible, configurable semantics for advanced usage
- No mandatory engineering methodology
- Domain-independent implementation
- Machine-readable, analyzable traceability
- Shared engineering information for humans and AI agents
- Deterministic, AI-independent traceability analysis

**DR;TL:** Define an engineering item by placing ^ immediately before its identifier at a supported structural boundary; reference it by writing its full identifier. Authored documentation and its incorporated source resources are the source of truth. MyST, embedded reStructuredText and local CSV support item authoring; diagrams contribute read-only references. Tracey derives identity, scope, explicit traceability and navigable output without a proprietary database.

Status: implementation and repository-controlled release preparation are integrated and verified; the first production release is not accepted. The approved Release 1 software baseline includes 70 software requirements, 56 test scenarios and 26 architectural decisions. The stakeholder specification records their motivation and allocation. G4 awaits external release-authority controls; production publication remains separately authorized. The documents below supersede the earlier exclamation-delimited and line-oriented design. Read the [continuation](06-continuation.md) for evidence status and remaining gates.

## Documentation

- [Engineering Handbook](https://hermesbaby.github.io/engineering-handbook/): common philosophy, methodology, standards, conventions, technology profiles and playbooks.
- [Tracey engineering tailoring](00-engineering-tailoring.md): exact project obligations, standards selection, quality and tool assurance, technology and documentation infrastructure.
- [User guide](01-user-guide.md): tutorials, authoring patterns and engineering workflows.
- [User reference](12-user-reference.md): structural syntax examples, CLI, configuration, directives, relationship vocabulary and diagnostics.
- [Ideas and impulses](15-ideas-and-impulses.md): suggestions for using Tracey in an engineering organization, starting with approvals by engineers and stakeholders.
- [Stakeholder requirements](02-a-stakeholder-requirements.md): motivation, stakeholders, needs, expected outcomes and software allocation.
- [Software requirements](02-software-requirements.md): normative behavior, decision tables and acceptance conditions.
- [Software design](03-software-design.md): architecture, design decisions, risks, infrastructure and release procedure.
- [Software test specification](04-software-test-specification.md): verification scenarios and explicit traces.
- [Technical feasibility](05-feasibility/index.md): hypotheses, evidence status and experiment plans.
- [Continuation](06-continuation.md): current evidence, requirement review, open decisions, phased work packages and release gates.
- [Choosing a Sphinx traceability extension](07-extension-comparison.md): informative comparison, design philosophies and practical tool-selection guidance.
- [Alignment with Foam and Obsidian](08-foam-obsidian-alignment.md): shared philosophy, syntax and scope differences, and using one Markdown repository with both knowledge management and Tracey.
- [Evolution strategy](09-evolution-strategy.md): configuration-light discovery, portable analysis, quality gates and future enhancements.
- [Traceability explorer](10-traceability-explorer.md): proposed HTML exploration, backlinks, orphan findings, CLI access and explicitly deferred or rejected Foam-inspired features.
- [Tracey Interchange Format](11-tracey-interchange-format.md): independent JSON schema, source and build provenance, optional scoped content, unified distributed inventory and engineering standards.
- [Domain-specific vocabularies](13-domain-vocabularies.md): reusable relationship resources, engineering family models and compliance-profile boundaries.
- [Engineering Handbook creation](14-engineering-handbook-creation.md): shared engineering guidance, tailoring, extraction plan, licensing and one-way traceability.
- [Review findings](99-review-findings.md): persistent independent review findings, corrective actions, dispositions and verification evidence.

## Document conventions

Definitions use the leading caret convention in the first column of tables or at the boundary of a heading or paragraph. References use full identifiers. STK identifies stakeholder roles, ACT operational actors, NEED stakeholder needs, STR stakeholder requirements, REQ software requirements, DD design decisions, ADR rationale-bearing architectural decisions, RSK risks, TST verification scenarios, EXP experiments, OD open technical questions and RF review findings. An identifier is defined once; links are not inferred from containment. Code examples are literal and do not define project items.

The project follows the documentation organization of [sphinx-filetree](https://github.com/basejumpa/sphinx-filetree/tree/main/docs). Documentation exercises the recovered Tracey implementation now. Filetree remains required for full dogfooding and release; the native toctree remains the interim fallback.

~~~{toctree}
:hidden:

00-engineering-tailoring
01-user-guide
12-user-reference
15-ideas-and-impulses
02-a-stakeholder-requirements
02-software-requirements
03-software-design
04-software-test-specification
05-feasibility/index
06-continuation
07-extension-comparison
08-foam-obsidian-alignment
09-evolution-strategy
10-traceability-explorer
11-tracey-interchange-format
13-domain-vocabularies
14-engineering-handbook-creation
99-review-findings
~~~
