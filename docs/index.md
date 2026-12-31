# sphinx-tracey

~~~{eval-rst}
.. raw:: html

   <p><strong><a href="sphinx-tracey.pdf">Download the complete software specification (PDF)</a></strong></p>
~~~

~~~{only} html
**[Try the live traceability explorer](03-specification/05-interface-specifications/02-traceability-explorer.md#live-explorer)** — browse the requirements and tests of this project, follow their links and inspect the coverage.
~~~

> “Sphinx, trace why!”

**Trace what. Understand why.**

sphinx-tracey is called **Tracey** for short, pronounced like the first name.

The name and the slogan reflect the purpose of engineering traceability: follow the relationships between items to understand why a requirement exists, why a design decision was made, or why a test is necessary. Traceability should be a natural part of writing engineering documentation, not a separate bureaucratic exercise.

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

Status: the first production release, 2026.12.31.1, is published and verified. The approved Release 1 software baseline includes 70 software requirements, 56 test scenarios and 26 architectural decisions. The stakeholder specification records their motivation and allocation. The documents below supersede the earlier exclamation-delimited and line-oriented design. Read [current project status](05-development-and-maintenance/05-current-status.md) for the remaining gates and the [evidence ledger](05-development-and-maintenance/08-evidence-ledger/index.md) for supporting records.

## Find your reading path

- **Discover Tracey:** [Product overview](01-overview/index.md) — one complete example, the benefits and the capabilities; a [comparison with alternatives](01-overview/06-solution-comparison.md) follows at the end.
- **Learn or use Tracey:** [User documentation](02-user-documentation/index.md) — tutorial, practical workflows and reference.
- **Integrate or develop Tracey:** [Product specification](03-specification/index.md) — requirements, architecture and interfaces.
- **Review or audit:** [Verification and assurance](04-verification-and-assurance/index.md) — test specification and evidence.
- **Maintain Tracey:** [Development and maintenance](05-development-and-maintenance/index.md) — project tailoring, current status, work and findings.
- **Explore future directions:** [Evolution](06-evolution/index.md) — strategy and historical decisions.

The shared [Engineering Handbook](https://hermesbaby.github.io/engineering-handbook/) is the authoritative resource for common methodology, standards, conventions and playbooks.

## Document conventions

Definitions use the leading caret convention in the first column of tables or at the boundary of a heading or paragraph. References use full identifiers. STK identifies stakeholder roles, ACT operational actors, NEED stakeholder needs, STR stakeholder requirements, REQ software requirements, DD design decisions, ADR rationale-bearing architectural decisions, RSK risks, TST verification scenarios, EXP experiments, OD open technical questions and RF review findings. An identifier is defined once; links are not inferred from containment. Code examples are literal and do not define project items.

The project follows the documentation organization of [sphinx-filetree](https://github.com/basejumpa/sphinx-filetree/tree/main/docs). Documentation exercises the recovered Tracey implementation now. Filetree remains required for full dogfooding and release; the native toctree remains the interim fallback.

~~~{toctree}
:hidden:

01-overview/index
02-user-documentation/index
03-specification/index
04-verification-and-assurance/index
05-development-and-maintenance/index
06-evolution/index
~~~
