# Stakeholder requirements

**DR;TL:** Tracey makes naturally authored, openly accessible engineering documentation traceable for human engineers and AI agents. Stable identities, explicit semantics, deterministic analysis and independent evidence address the gaps between file history and engineering reasoning.

This product-owner-approved stakeholder baseline records the motivation and intended outcomes of the existing software specification. It does not expand Release 1 functionality, change acceptance criteria, or claim that all stakeholder outcomes have been validated. Stakeholder roles and their associations are elicited from the originating author's experience and represent the initial product-owner interpretation, not independently interviewed representatives of every role.

## Motivation and unmet needs

The originating stakeholder is Alex Mann-Wahrenberg, a systems and software engineer and the author of [Docs-as-Code Meets the Auditor](https://github.com/basejumpa/basejumpa.github.io/blob/ab99fb2876fe3362aa4c3d0bdb405c405985e8dc/docs/blog/2026-12-Docs-As-Code-Meets-The-Auditor/index.md). His experience with established traceability extensions motivates a document-centric approach: a requirement should be the section, paragraph or table row itself, rather than a separate information object that interrupts the document. See the [extension comparison](../01-overview/06-solution-comparison.md) for a balanced discussion of alternatives.

Established extensions define items and links with dedicated directives. For the originating stakeholder, this creates a second world of information objects beside the natural structure of the document. Documents, chapters, sections, paragraphs and tables have organized human thought for centuries, and authors use them without training. Tracey therefore makes this existing structure traceable instead of adding another one. Authors can do so from the beginning or at a later stage, when the text has settled.

~~~{figure} ../_figures/auditor-second_world.drawio.svg
:alt: With directives, items and links exist beside the chapters, sections, paragraphs and tables of the document. With Tracey, the paragraphs and sections themselves are the items.

Two worlds or one. Identifiers are fictional.
~~~

Git records changes to files and lines. Engineers reason about stable items and their relationships. Reviews, releases, and documentation publishing do not by themselves establish semantic coverage, the meaning or authority of approvals, or confidence in the tool's observations.

~~~{figure} ../_figures/auditor-files_and_items.drawio.svg
:alt: Git compares files while an auditor follows a risk, requirement and verification case.

The file-level and engineering-level views answer different questions. Identifiers are fictional.
~~~

Three gaps motivate the product and define its boundaries:

- **Identity:** stable engineering items and explicit typed relationships are necessary for meaningful traceability. This is Tracey's primary responsibility.
- **Meaning:** a review or merge records activity but does not by itself establish the meaning, authority or effective date of an approval. Tracey exposes authored claims; organizational approval procedures and suitable evidence remain separate.
- **Trust:** a successful build does not prove that every intended relationship was recognized. Tracey provides diagnostics, provenance and configurable coverage checks, not certification or proof of engineering adequacy.

~~~{figure} ../_figures/auditor-four_questions.drawio.svg
:alt: Four audit questions distinguish revision history, engineering identity, approval meaning and trust.

The three gaps complement Git's revision history.
~~~

The illustrations in this chapter and the linked comparison/assurance chapters are adapted or reproduced from the article by Alex Mann-Wahrenberg (2026), CC BY-SA 4.0; see [figure attribution](https://github.com/hermesbaby/sphinx-tracey/blob/main/docs/_figures/auditor-attribution.md). Fictional identifiers in illustrations are deliberately distinct from binder identities.

## Stakeholder roles and operational actors

A stakeholder represents an interest in Tracey's intended use or outcomes. One person may represent several roles. AI assistants and AI agents are operational actors acting within human-defined boundaries, not independent holders of approval authority.

| ID                    | Stakeholder role                                                         | Has                                                                            |
| :-------------------- | :----------------------------------------------------------------------- | :----------------------------------------------------------------------------- |
| ^STK:Author           | Author of engineering documentation                                      | NEED-001, NEED-002, NEED-003, NEED-010, NEED-011, NEED-013                     |
| ^STK:Engineer         | Systems or software engineer                                             | NEED-003, NEED-004, NEED-005, NEED-007, NEED-009, NEED-011, NEED-012, NEED-017 |
| ^STK:Reviewer         | Engineering reviewer                                                     | NEED-004, NEED-005, NEED-008, NEED-009, NEED-013, NEED-016, NEED-017           |
| ^STK:Architect        | Systems or software architect                                            | NEED-002, NEED-004, NEED-006, NEED-007, NEED-012, NEED-017                     |
| ^STK:QualityManager   | Quality and regulatory affairs representative                            | NEED-005, NEED-008, NEED-009, NEED-016                                         |
| ^STK:Auditor          | Internal or external auditor                                             | NEED-004, NEED-005, NEED-008, NEED-009                                         |
| ^STK:Maintainer       | Maintainer of documentation infrastructure                               | NEED-003, NEED-006, NEED-007, NEED-010, NEED-014, NEED-015                     |
| ^STK:Integrator       | Developer integrating Tracey with other tools                            | NEED-006, NEED-007, NEED-012, NEED-015, NEED-016                               |
| ^STK:Reader           | Consumer of published engineering documentation                          | NEED-001, NEED-004, NEED-010                                                   |
| ^STK:ProductOwner     | Product owner of sphinx-tracey                                           | NEED-005, NEED-008, NEED-014, NEED-016                                         |
| ^STK:AIUser           | Engineer using AI assistants or delegating work to AI agents             | NEED-011, NEED-012, NEED-013, NEED-014, NEED-015, NEED-016, NEED-017           |
| ^STK:AIToolIntegrator | Developer integrating engineering information into AI-assisted workflows | NEED-006, NEED-011, NEED-012, NEED-014, NEED-015, NEED-016, NEED-017           |

| ID               | Operational actor                                                                              |
| :--------------- | :--------------------------------------------------------------------------------------------- |
| ^ACT:AIAssistant | Supports the human engineer in authoring, review and analysis.                                 |
| ^ACT:AIAgent     | Performs delegated engineering activities within established authority and quality boundaries. |

## Stakeholder needs

| ID        | Need                                                                                                                     |
| :-------- | :----------------------------------------------------------------------------------------------------------------------- |
| ^NEED-001 | Engineering documentation needs to remain pleasant to read even when it contains hundreds of traceable items.            |
| ^NEED-002 | Authors need to express engineering thoughts without organizing them around tool-specific information objects.           |
| ^NEED-003 | Authors need to maintain traceability without redundant manual lists of items and relationships.                         |
| ^NEED-004 | Engineers need to follow the reasoning behind requirements, decisions, risks and tests.                                  |
| ^NEED-005 | Reviewers need to identify missing or inconsistent traceability before accepting engineering work.                       |
| ^NEED-006 | Engineering organizations need to retain ownership and control of their specification data.                              |
| ^NEED-007 | Engineering teams need to manage traceability across repositories, branches and releases.                                |
| ^NEED-008 | Users in regulated environments need to understand the limitations and potential failures of their traceability tooling. |
| ^NEED-009 | Engineers need to distinguish declared relationships from actual verification and approval evidence.                     |
| ^NEED-010 | Authors need engineering documentation to remain useful independently of the traceability tool.                          |
| ^NEED-011 | Engineers need to collaborate with AI assistants and AI agents using the same authoritative engineering information.     |
| ^NEED-012 | Engineers need AI agents to navigate the relationships and reasoning behind engineering work.                            |
| ^NEED-013 | Engineers need to detect traceability inconsistencies and omissions in AI-generated changes.                             |
| ^NEED-014 | Engineers need to resume work with different AI agents without losing relevant project knowledge.                        |
| ^NEED-015 | Engineers need to avoid dependence on a particular AI provider, model or proprietary AI infrastructure.                  |
| ^NEED-016 | Reviewers need engineering quality assessments to be reproducible and independent of probabilistic AI judgments.         |
| ^NEED-017 | AI-assisted engineering teams need to identify potentially affected engineering items when a change is proposed.         |

## Stakeholder requirements

Stakeholder requirements describe expected outcomes independently of the selected syntax, algorithms, data formats and architecture. The software requirements specify observable software obligations. Some stakeholder outcomes also depend on engineering procedures or external evidence; an allocated software requirement alone does not establish stakeholder satisfaction.

| ID       | Title                           | Stakeholder requirement                                                                                                            | Refines                                          |
| :------- | :------------------------------ | :--------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------- |
| ^STR-001 | Human-first documentation       | Engineering documentation shall remain naturally structured and readable for human readers.                                        | NEED-001, NEED-002, NEED-010                     |
| ^STR-002 | Document-centric authoring      | Authors shall be able to identify existing document structures as engineering items without introducing dedicated item containers. | NEED-001, NEED-002, NEED-003                     |
| ^STR-003 | Minimal authoring overhead      | Ordinary traceability usage shall require minimal additional markup and configuration.                                             | NEED-002, NEED-003                               |
| ^STR-004 | Tool-independent documents      | Authored documentation shall remain readable and maintainable without Tracey.                                                      | NEED-001, NEED-006, NEED-010, NEED-015           |
| ^STR-005 | Stable identity                 | Engineering items shall retain their identity when their location within the documentation changes.                                | NEED-004, NEED-007, NEED-014                     |
| ^STR-006 | Single source of truth          | Traceability information shall be derived from authoritative engineering documentation without redundant manual maintenance.       | NEED-003, NEED-006, NEED-010, NEED-011, NEED-014 |
| ^STR-007 | Explicit relationship semantics | Engineers shall be able to distinguish different kinds of engineering relationships unambiguously.                                 | NEED-004, NEED-005, NEED-009, NEED-012           |
| ^STR-008 | Methodological independence     | Users shall be able to apply Tracey within different engineering methodologies and application domains.                            | NEED-002, NEED-006                               |
| ^STR-009 | Traceability assessment         | Reviewers shall be able to identify missing, incomplete and inconsistent traceability.                                             | NEED-004, NEED-005, NEED-008, NEED-013           |
| ^STR-010 | Automated quality gates         | Engineering teams shall be able to evaluate project-specific traceability criteria automatically in CI.                            | NEED-005, NEED-008, NEED-013, NEED-016           |
| ^STR-011 | Distributed documentation       | Engineers shall be able to establish traceability across independently maintained documentation projects.                          | NEED-007, NEED-014                               |
| ^STR-012 | Interoperability                | Engineering organizations shall be able to consume traceability information independently of Sphinx and Tracey.                    | NEED-006, NEED-010, NEED-012, NEED-015           |
| ^STR-013 | Auditable provenance            | Users shall be able to establish the origin and revision of traceability information.                                              | NEED-004, NEED-007, NEED-008, NEED-009, NEED-014 |
| ^STR-014 | Trustworthy results             | Users shall be informed of conditions that prevent a reliable or complete traceability assessment.                                 | NEED-005, NEED-008, NEED-009, NEED-013, NEED-016 |
| ^STR-015 | Non-destructive operation       | Traceability tooling shall not unintentionally modify authoritative engineering documentation.                                     | NEED-003, NEED-006, NEED-010                     |
| ^STR-016 | Responsive workflow             | Traceability processing shall not unreasonably interrupt normal iterative documentation authoring.                                 | NEED-003, NEED-007                               |
| ^STR-017 | Publication independence        | Engineers shall be able to publish and use traceability information in different output media.                                     | NEED-001, NEED-006, NEED-010                     |
| ^STR-018 | Tool assurance                  | Organizations shall have access to version-specific information and evidence supporting their assessment of Tracey's suitability.  | NEED-005, NEED-008, NEED-009, NEED-016           |
| ^STR-019 | Shared engineering information  | Human engineers and AI agents shall be able to access and contribute to the same authoritative engineering documentation.          | NEED-001, NEED-006, NEED-011, NEED-014           |
| ^STR-020 | AI-accessible semantics         | Engineering identities and explicitly declared relationships shall be accessible to AI-assisted engineering tools.                 | NEED-004, NEED-011, NEED-012                     |
| ^STR-021 | Deterministic assurance         | Traceability analysis and quality-gate evaluation shall produce reproducible results independently of AI models.                   | NEED-005, NEED-008, NEED-013, NEED-016           |
| ^STR-022 | AI-independent operation        | Traceability tooling shall operate without requiring an AI service, AI model or AI-specific infrastructure.                        | NEED-006, NEED-010, NEED-015, NEED-016           |
| ^STR-023 | Continuity of engineering work  | Engineering information and its relationships shall remain accessible independently of previous AI interactions and sessions.      | NEED-006, NEED-007, NEED-011, NEED-014, NEED-015 |
| ^STR-024 | Change impact analysis          | Engineers and AI agents shall be able to explore existing engineering relationships to identify potentially affected items.        | NEED-004, NEED-012, NEED-017                     |
| ^STR-025 | Equal quality expectations      | Engineering information authored by humans and AI agents shall be subject to the same traceability and consistency criteria.       | NEED-005, NEED-011, NEED-013, NEED-016           |

## AI-assisted engineering and deterministic assurance

Human engineers, AI assistants and AI agents work with the same authoritative Markdown and Git-controlled documentation under the [Engineering Handbook methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html). AI assistance may suggest requirements, relationships, decisions and tests. Accepted information belongs in the relevant engineering work product, not solely in an AI conversation.

Tracey is designed to support AI-assisted engineering, not to depend on artificial intelligence. It derives explicit semantic facts using deterministic rules; REQ-041 excludes AI/NLP inference. AI agents can consume the documentation, canonical index and CLI results without special integration infrastructure. The recorded relationships and objective quality criteria apply equally to human-authored and AI-authored changes. Humans remain responsible for review, engineering judgment, scope authorization, acceptance, and the suitability of the tool.

| Capability                                 | AI assistant or agent                         | Tracey                                                     |
| :----------------------------------------- | :-------------------------------------------- | :--------------------------------------------------------- |
| Understand natural-language intent         | May interpret or propose; probabilistic.      | No semantic inference.                                     |
| Propose engineering items or relationships | May suggest changes within delegated scope.   | Processes explicit authored claims.                        |
| Evaluate declared relationship coverage    | May assist interpretation.                    | Deterministic evaluation against defined criteria.         |
| Preserve engineering knowledge             | May write agreed information into the binder. | Provides identities, links and revision-specific evidence. |
| Approve or certify engineering work        | No independent authority.                     | No approval or certification function.                     |

Potential additional AI integrations, such as a tool interface for querying existing traceability facts, are [evolution candidates](../06-evolution/01-evolution-strategy.md), not part of this allocation baseline.

## Relationship model and allocation

The binder uses the existing built-in derivation relationship and two local predicates, `has` and `refines`. These local predicates are configured in the binder's own vocabulary, not added to Tracey's packaged defaults. Named stakeholder and actor identities are singletons; numbered needs and stakeholder requirements use inferred families. The diagram shows the canonical directions, not implied edges or a mandatory metamodel for other users.

~~~{uml}
:caption: Stakeholder, need, stakeholder requirement, software requirement and verification model.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "STK\nStakeholder" as stk
class "NEED\nStakeholder need" as need
class "STR\nStakeholder requirement" as str
class "REQ\nSoftware requirement" as req
class "TST\nVerification scenario" as tst
stk --> need : has
str --> need : refines
req --> str : derives-from
tst --> req : verifies
@enduml
~~~

The explicit software allocations are maintained in the [software requirements](02-software-requirements.md#stakeholder-derivation). Each approved software requirement keeps its existing identifier, normative text and verification obligations. For example, the stakeholder's desire for document-centric authoring is independent of the selected caret syntax; stable identity is independent of the particular allocation algorithm.

The following live reports use Tracey's existing analysis engine and evaluate declared direct links, not validation of needs, test execution or approval. These documentation checks complement, rather than replace, the existing requirement-to-test gate.

### Need-to-stakeholder-requirement coverage

~~~{tracey-report}
:source: NEED
:target: STR
:relationship: refines
:direction: backward
:min-coverage: 100
:uncovered:
~~~

### Stakeholder-to-software allocation coverage

~~~{tracey-report}
:source: STR
:target: REQ
:relationship: derives-from
:direction: backward
:min-coverage: 100
:uncovered:
~~~

### Software requirements with a stakeholder origin

~~~{tracey-report}
:source: REQ
:target: STR
:relationship: derives-from
:direction: forward
:min-coverage: 100
:uncovered:
~~~

### Stakeholder-to-verification connectivity

~~~{tracey-report}
:source: STR
:target: TST
:relationship: derives-from, verifies
:direction: backward
:max-depth: 2
:uncovered:
~~~

This last report observes paths through software requirements and existing verification scenarios. A path is neither an inferred verification edge nor proof of stakeholder validation. Future changes that introduce requirements with a purely technical, risk-control or process origin need an explicit disposition and an agreed adjustment of the origin gate; no existing test gate is waived.
