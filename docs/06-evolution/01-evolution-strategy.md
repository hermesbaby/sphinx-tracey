# Evolution strategy

**DR;TL:** The evolution strategy increases the expressive, analytical and validation capabilities of sphinx-tracey without imposing additional complexity on authors who do not need them. It derives the information model from authoritative engineering sources, produces a builder-independent portable report and uses one analysis engine for locally parameterized Sphinx views and independent command-line quality gates.

This document complements the [extension comparison](../01-overview/06-solution-comparison.md) and [Foam and Obsidian alignment](../01-overview/05-ecosystem-and-interoperability.md). It records the agreed architectural direction and candidate enhancements inspired by Melexis and Sphinx-Needs. Tracey includes TIF, exact provenance, unified Git inventory, Typer CLI, independent analysis/quality gates, automatic type discovery and the HTML explorer. Other candidate ideas are not automatically approved. Architecture decisions are recorded in the [software design](../03-specification/03-software-design/index.md); proposed behavior must pass the normal requirements, design and verification process before entering a release.

The [Tracey Interchange Format](../03-specification/05-interface-specifications/01-tracey-interchange-format.md) further elaborates the portable report contract, source and build provenance, optional content, unified Git inventory and conformance boundaries.

## Philosophical compatibility

The [project philosophy](../index.md#project-philosophy) is the baseline for evaluating proposed extensions.

Traceability should serve engineering. Engineering should not have to serve the traceability tool.

Evaluate every proposed enhancement against these criteria:

- Human-first documentation: the primary purpose is communication between people.
- Minimal intrusion: preserve ordinary Markdown, native structures and existing sources.
- Explicit semantics: do not infer engineering claims from arbitrary prose, proximity or diagram topology.
- Convention over configuration: derive information from source and environment instead of redundantly declaring it.
- Single source of truth: derive models and views from authored information; do not maintain a second editable copy.
- Tool independence: documents should remain useful without the extension.
- Optional complexity: authors who do not need an advanced capability should not have to learn or configure it.

When a feature needs information, the design prefers the following order:

1. **Discover** it in authoritative authored content.
2. **Reuse** existing Sphinx, Git or environment information.
3. **Parameterize locally** at the point of use, through directive options or command-line arguments.
4. **Configure globally** only where the preceding approaches cannot reasonably provide the information (for example the location of an optional external inventory).

The absence of global configuration does not imply the absence of explicit engineering semantics. The desired intelligence is deterministic discovery and reuse, not speculative NLP or AI interpretation.

## Architectural boundaries

The design separates the authoring, semantic and analysis/presentation layers. It preserves the simplicity of the authoring layer and evolves the derived model carefully; advanced queries and views that need no new authoring markup remain open for consideration.

```text
Authored documents and incorporated resources
                     |
             Semantic discovery
                     |
           Canonical engineering model
                  /      \
                 /        \
     Portable model report   In-document views
                |                  |
       Independent CLI      Sphinx directives
       quality evaluation   tables, matrices, charts
```

The same query and analysis engine serves both consumers. The report is derived, not a second source of truth. Rendered views and generated items must never reenter discovery as authored evidence.

Architecture decisions ADR-008 through ADR-012 establish this direction. DD-23 through DD-26 describe initial design consequences. Exact public interfaces, data schemas, relation discovery grammar and release scope remain to be elicited and verified.

## Discover the engineering information model

Item families already emerge from identified document scopes. Extend that principle to relationship claims: construct the effective vocabulary from explicitly selected resources without mandatory project configuration, then register eligible typed claims using the canonical vocabulary types. Discovery must be deterministic across file ordering, clean/incremental builds and parallel workers, including selected external snapshots.

The current supported vocabulary already makes examples like this unambiguous:

```markdown
| ID      | Description         | Verifies |
| ------- | ------------------- | -------- |
| ^TC-001 | Authentication test | REQ-001  |
| ^TC-002 | Authorization test  | REQ-002  |
```

ADR-020 establishes a common declarative relationship vocabulary for the packaged default resource, optional dedicated YAML files and optional inline YAML. It replaces the earlier candidate of first-use declaration directly in Markdown. Authors can add types without editing Python vocabulary code or creating a mandatory global catalog. Explicit mappings establish canonical identity, inverse direction, multilingual aliases and optional family constraints. The vocabulary itself contributes no relationship edges. Unqualified columns, free-form prose and graphical topology do not create typed claims; removing an authored claim removes its edge when no other evidence remains. Removing a selected vocabulary type removes its recognition in the local authored model. Existing configured extensions remain compatible.

Optional discovery of item attribute names and values is another candidate. For example, an ordinary table may already contain status, safety classification or priority. Reuse explicitly identifiable native structures instead of mandatory custom item containers. Do not infer the meaning, type or allowed values of ordinary columns without a reliable convention. Family-specific schemas and dynamic values are later candidates, not prerequisites for authoring.

## Builder-independent reporting

The canonical model should be available separately from HTML, LaTeX and PDF. Extend the existing model export rather than invent a second semantic extraction pipeline.

Portable model exchange uses a documented, versioned JSON schema. JSON is a standard serialization format, but the schema itself is Tracey-specific unless an existing interoperability standard is adopted. Include enough information to reproduce and interpret queries: identities, types, scoped content or the available content representation, direct edges, occurrence and source provenance, selected inventory snapshots, diagnostics and completeness/validity metadata. Define ordering, compatibility, retention, privacy and handling of incomplete or stale inputs. A report generated from invalid or incomplete inputs must not claim valid complete coverage.

Additional candidate outputs:

- SARIF for source-located diagnostics and actionable findings, including missing traces.
- JSON or JUnit XML for results of an explicitly requested quality evaluation.
- CSV for simple tabular exchange when it adds value, not as the canonical graph format.

A separate report should not require generation of a rendered document. The existing Tracey builder is the natural starting point. Exact file names, schema revisions and automatic emission policies remain interface decisions.

## Independent command-line evaluation

The approved Release 1 design includes an independent reader of an existing exported model. It should not need to rebuild documentation, fetch a new inventory or inspect unpublished local edits. It evaluates the exact report snapshot supplied by the caller. Different CI stages may apply different criteria to the same report.

Illustrative interface, not a frozen CLI:

```bash
sphinx-tracey check model.json \
  --source SWR \
  --relationship verified_by \
  --target TC \
  --min-coverage 100
```

Illustrative output:

```text
Source items:          120
Covered items:         117
Uncovered items:         3
Coverage:                97.5%
Required coverage:      100.0%
FAIL
```

Proposed exit-code contract: zero means the criterion is satisfied; one means a valid evaluation did not satisfy it; two means invalid arguments, incompatible or invalid report, or inability to perform the evaluation. Machine-readable evaluation output is an additional candidate. Exact exit codes and multiple-check composition require verification.

Coverage counts unique source items with at least one qualifying target, not the number of occurrences or edges. Explicitly select relationship type and direction, item sets, project/branch scope and (for multi-hop analysis) allowed path semantics. Compare exact values before display rounding. Report the numerator, denominator and uncovered set. Distinguish an empty selection from complete coverage; missing data or failed evaluation must not pass silently. Define how unresolved edges and cached or external information affect a criterion.

A verification relationship is evidence of a declared trace, not evidence that a test passed. Actual execution metrics require authoritative test results with their own provenance.

## Locally parameterized document views

Following the flexible Melexis approach, request a report where it is needed in the document. Options on a directive describe the selection, traversal and presentation without adding global settings or annotations to every item. Specialized markup for a generated view is acceptable: it is not specialized markup for the original engineering information.

Illustrative matrix and list syntax, not the current guaranteed interface:

````markdown
```{tracey-matrix} Requirements verification
:source: SWR
:target: TC
:relationship: verified_by
:statistics:
```

```{tracey-list} Uncovered software requirements
:source: SWR
:target: TC
:relationship: verified_by
:uncovered:
```

```{tracey-explorer}
:family: SWR, TC
:view: matrix
```
````

CLI options and directive arguments share the same selection vocabulary and semantics. Shared concepts include source and target selection, relationship type/direction, traversal depth/path, uncovered items, sorting and minimum coverage. A presentation directive may have view-specific options, while the independent reader may have machine-output and exit-status options. Reuse current directives and their semantics where possible; review compatibility before changing public names. Do not introduce a proprietary query language until actual use cases justify it.

An optional document-local coverage check could use the common evaluator and report a Sphinx diagnostic; CI thresholds can instead be defined entirely by command-line arguments without modifying the engineering documents. The interactive HTML explorer is elaborated in the [traceability explorer concept](../03-specification/05-interface-specifications/02-traceability-explorer.md). It should use tables, cards, trees and matrices rather than 2D node-edge diagrams; the example directive is only a candidate.

(candidate-capabilities)=

## AI-assisted engineering integration candidates

AI-assisted engineering is an intended use of the existing document, CLI and interchange model; the [stakeholder requirements](../03-specification/01-stakeholder-requirements.md) record its needs and constraints. The following are possible future improvements, not approved Release 1 features:

- Document additional CLI workflows for AI agents, including explainable change-impact queries.
- Support efficient selective context from item scopes using explicitly permitted source access.
- Evaluate semantic differences between revisions for changed and missing relationships.
- Explore an optional MCP interface exposing read-only query and validation capabilities.
- Consider externally generated relationship suggestions that require explicit author acceptance; no probabilistic inference enters the authoritative model.

The core remains deterministic and AI-independent. Preserve project permissions, provenance, source ownership and tool-validation boundaries.

## Candidate capabilities

The following opportunities should be evaluated for value, feasibility and philosophical compatibility before requirements are approved.

| Candidate                                       | Inspiration           | Fit                    | Suggested priority |
| :---------------------------------------------- | :-------------------- | :--------------------: | :----------------: |
| Coverage statistics and missing-trace lists     | Melexis               | Strong                 | High               |
| Independent coverage thresholds / quality gates | Melexis               | Strong                 | High               |
| Multi-hop coverage and traceability matrices    | Melexis               | Strong                 | High               |
| Common filtering and traversal                  | Sphinx-Needs          | Strong                 | High               |
| Interactive traceability explorer and backlinks | Foam                  | Strong                 | High               |
| Semantic diff between revisions                 | Git / both extensions | Strong                 | High               |
| Change impact analysis                          | Both extensions       | Strong                 | High               |
| Charts and visual reports                       | Both extensions       | Strong                 | Medium             |
| Optional attributes in native structures        | Both extensions       | Conditional            | Medium             |
| Optional declarative validation schemas         | Sphinx-Needs          | Conditional            | Medium             |
| Test execution result integration               | Both extensions       | Strong with provenance | Medium             |
| External information connectors                 | Sphinx-Needs          | Conditional            | Low                |
| Dynamic attribute computation / rich layouts    | Sphinx-Needs          | Conditional            | Low                |

Approved on-demand multi-hop analysis through CLI, Sphinx directives and HTML explorer shall find explicable paths through existing direct edges, not create new authored relationships or claim transitive satisfaction. The proposed interactive explorer provides direct and multi-hop navigation through tables, cards, trees and matrices, not generated 2D node-edge diagrams. Derived displays remain outside input discovery. Existing read-only extraction from authored drawings is unaffected.

Semantic diff should compare compatible model snapshots: added, changed or retired items; changed direct relationships; newly uncovered items; and potentially impacted downstream items. Distinguish changed content from mere source movement or formatting, and an impact candidate from a proven defect. Preserve revision and branch provenance. Do not silently compare incomplete or incompatible snapshots.

Optional attributes and constraints must preserve natural document authoring. External integrations should consume authoritative information with provenance; prefer a portable interface or companion adapter over managing third-party ALM systems. Never duplicate actual test outcomes in authored documents merely to make them queryable.

## Approaches to avoid

Native MCP, placeholder items, item transclusion, mandatory project-wide catalogs, general note management and 2D node-edge explorer rendering are not planned. Spreadsheet semantics, arbitrary NLP, graphical source write-back and certification claims are excluded from the current requirements.

- Mandatory dedicated item directives, manually registered families or relationship-type lists, and universal metadata schemas.
- Repeating per-item information in configuration files or a separate editable database.
- Automatic engineering claims from arbitrary prose, ordinary table headers, nesting or graphical topology.
- Independent, inconsistent implementations of the same filter or coverage rule in views and the CLI.
- Including generated views in the semantic input, causing self-reinforcing or duplicate traces.
- Large collections of built-in external connectors or general project management features unrelated to Tracey's purpose.
- Placeholder items for unresolved references, item transclusion and an AI-specific MCP server; see the [Foam-inspired evolution decisions](../03-specification/05-interface-specifications/02-traceability-explorer.md).

(adoption-process)=

## Adoption process

Use the [development methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html) and continue to maintain requirements, design decisions, test scenarios and executable tests together. Architecture decisions record the rationale and boundaries; detailed design choices describe how they may be realized; candidate capabilities remain subject to product-owner prioritization and acceptance criteria. No candidate becomes a first-release requirement merely by appearing here.

Start with representative fixtures for discovery, reporting, coverage and shared query semantics. Test unknown or conflicting relationship declarations, repeated discovery, removal and incremental/parallel equivalence; report validity, schema versions and external provenance; empty selections, directional coverage, duplicate edges and invalid reports; CLI exit status and equality with document views. Review actual HTML/PDF views and verify that reports and evaluations are deterministic independently of the presentation builder.
