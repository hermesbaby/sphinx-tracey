# Conventions

The engineering documentation serves human readers first, including readers whose first language is not English. It uses clear, natural American English and precise engineering terminology. A specification describes the product and its obligations; it is not an implementation prompt. The writing conventions apply equally to human and AI contributors.

## Reference framework

The following sources inform the writing conventions. Their adoption is selective and does not establish conformance to the publications.

- [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html) provides the requirements-engineering context and the basis for well-formed requirements.
- [INCOSE Guide to Writing Requirements, version 4 (2023), summary sheet](https://www.incose.org/docs/default-source/working-groups/requirements-wg/guidetowritingrequirements/incose_rwg_gtwr_v4_summary_sheet.pdf) provides practical guidance on necessary, appropriate, unambiguous, complete, singular, feasible, verifiable, correct and conforming requirements.
- [ISO/IEC Directives, Part 2, clause 7](https://www.iec.ch/standards-development/isoiec-directives-part-2) provides the convention for differentiating obligations, recommendations, permissions and capabilities.
- [ASD-STE100, Issue 9 (2025)](https://www.asd-ste100.org/about_STE.html), especially its descriptive-writing guidance in Part 1, informs readability, terminology consistency, sentence structure and the distinction between description and procedure. The controlled dictionary and fixed sentence-length limits are not mandatory.
- The [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/global-communications/writing-tips) and [Google Developer Documentation Style Guide](https://developers.google.com/style/voice) provide complementary guidance for natural, readable software documentation.

## Language by document purpose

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

A requirement normally follows the pattern: subject + shall (or shall not) + behavior or property + any conditions, constraints and acceptance criteria. For example, "The tool shall resolve identifiers using case-sensitive exact matching." The architecture describes the agreed design: "The identity registry uses case-sensitive exact matching." Present-tense design descriptions do not assert that a mechanism is already implemented; implementation status remains explicit and separate.

## Normative language

| Form      | Meaning                                                      |
| --------- | ------------------------------------------------------------ |
| shall     | An obligation imposed by the specification.                  |
| shall not | A prohibition imposed by the specification.                  |
| should    | A recommendation, not a mandatory requirement.               |
| may       | A permitted option.                                          |
| can       | A possibility or capability, not a permission or obligation. |
| must      | An external constraint, where that distinction is necessary. |

Use the same modal meaning consistently. Do not silently convert an obligation to a recommendation, a permission to a capability, or an informative statement to a requirement. The imperative mood is appropriate for steps and contributor instructions, but not for product descriptions or the normal formulation of software requirements.

## General writing conventions

- Use an explicit subject and active voice when that clarifies responsibility. Passive voice is appropriate when the actor is irrelevant or already clear.
- Prefer complete sentences, short focused paragraphs and one principal idea per sentence. Use headings, lists, tables and diagrams when they communicate the structure more clearly than prose.
- Use one consistent term for each engineering concept. Preserve exact technical terms, identifiers, API names, grammar and source syntax; introduce definitions rather than substitute approximate synonyms.
- Prefer direct, precise wording over telegraphic fragments, unnecessary abstractions, repetition and vague qualifiers. State conditions, limits, units, exceptions and responsibility explicitly when established.
- Requirements should be independently understandable and verifiable. Prefer singular requirements for new specifications; use separate statements within an existing artifact when this improves readability without changing scope. Do not split or merge existing identified artifacts as a purely editorial operation.
- Keep normative text, rationale, examples, planned behavior and observed evidence distinguishable. An illustrative example is not an additional requirement or verification result.
- Treat readability targets as guidance, not a mechanical word-count gate. Semantic precision takes precedence over brevity and sentence-length targets.

## Meaning-preserving editorial revisions

A linguistic revision is a refactoring of the specification, not a change to the agreed product. Before editing, identify the exact baseline revision. Compare each revised artifact with its original and preserve all obligations, prohibitions, permissions, optionality, actors, conditions, logical operators, quantifiers, limits, exceptions, error handling, acceptance criteria and implementation or verification status. Preserve intended ambiguity if resolving it would require a product-owner decision; record the issue separately rather than guess.

Keep artifact identifiers, defining anchors, structural scopes, relationship types and endpoints, and authored trace references intact. Do not alter literal examples, grammar, decision tables, code, historical evidence or test inputs while improving surrounding prose unless separately justified and approved. In documentation processed by a traceability tool, wording and structural changes can affect recognized occurrences and typed edges even when the prose appears equivalent.

Review the old and new text artifact by artifact, checking that the revised statement implies the original and the original implies the revised statement. An excluded option must not become merely optional. An explicit verification activity must not become only a statement of its expected result. Introducing a grammatical subject must neither impose a new component responsibility nor broaden the scope of an obligation. Preserve the approval status of planned capabilities separately from implementation status. Use an independent reviewer when available. Compare the derived trace models from the baseline and revision for artifact identities, families, semantic edges, authored reference ownership and diagnostics; allow only justified presentation and source-position differences. Verify applicable regression tests and strict documentation builds with actual HTML and PDF output. Automated checks supplement semantic review but cannot establish equivalence of natural-language specifications on their own.

Record the baseline, the scope of the editorial change, semantic-review results, trace comparison and build evidence. Keep editorial changes separate from changes of behavior, requirements, decisions or evidence. If equivalence is uncertain or the original is inconsistent, stop the affected rewrite and obtain product-owner agreement in a separate change.

## Documentation identity and presentation

Engineering documentation is a controlled source artifact, but exported pages often circulate separately from Git or the complete document. Readers need to identify the project, document, revision and canonical source repository. Use human-readable provenance, not a second source of truth or a certification of review, approval or release. A dirty working tree, unknown metadata and incomplete history must not be presented as an exact clean release. Keep private credentials and machine-local details out of published metadata.

Prefer readable layouts, adaptive figures and useful table widths over hardcoded presentation tweaks. Preserve aspect ratio, captions and native numbering and destinations; verify the actual rendered outputs, including pagination, links, cover and representative pages. Technology-specific geometry and styling belong to the relevant profile or product tailoring.

## Repository conventions

Use version-controlled source, reproducible dependency definitions, documented quality commands and narrow, justified exclusions. Preserve historical evidence and original fixture bytes. Use clear contributor entry points with reading order and precise commands. Do not bypass checks by broadening exclusions or suppressing tests. Project-specific settings, build tooling and commands remain in project instructions.
