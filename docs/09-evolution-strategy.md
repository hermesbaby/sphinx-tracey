# Evolution strategy

**DR;TL:** The evolution strategy increases the expressive, analytical and validation capabilities of sphinx-tracey without imposing additional complexity on authors who do not need them. It derives the information model from authoritative engineering sources, produces a builder-independent portable report and uses one analysis engine for locally parameterized Sphinx views and independent command-line quality gates.

This document complements the [extension comparison](07-extension-comparison.md) and [Foam and Obsidian alignment](08-foam-obsidian-alignment.md). It records the agreed architectural direction and candidate enhancements inspired by Melexis and Sphinx-Needs. Release 1 includes TIF, exact provenance, unified Git inventory, Typer CLI, independent analysis/quality gates, automatic type discovery and the HTML explorer as approved in G1. Other candidate ideas are not automatically approved. Architecture decisions are recorded in the [software design](03-software-design.md); proposed behavior must pass the normal requirements, design and verification process before entering a release.

The [Tracey Interchange Format](11-tracey-interchange-format.md) further elaborates the portable report contract, source and build provenance, optional content, unified Git inventory and conformance boundaries.

## Philosophical compatibility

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

The same query and analysis engine serves both consumers. The report is derived, not a second source of truth. Rendered views and generated artifacts must never reenter discovery as authored evidence.

Architecture decisions ADR-008 through ADR-012 establish this direction. DD-23 through DD-26 describe initial design consequences. Exact public interfaces, data schemas, relation discovery grammar and release scope remain to be elicited and verified.

## Discover the engineering information model

Artifact families already emerge from identified document scopes. Extend that principle to relationship types: when an eligible, explicitly typed relationship is encountered for the first time, register its type in the effective model without requiring a project-level declaration. Subsequent occurrences use the same canonical type. Discovery must be deterministic across file ordering, clean/incremental builds and parallel workers, including selected external snapshots.

The current supported vocabulary already makes examples like this unambiguous:

```markdown
| ID      | Description         | Verifies |
| ------- | ------------------- | -------- |
| ^TC-001 | Authentication test | REQ-001  |
| ^TC-002 | Authorization test  | REQ-002  |
```

A future mechanism should allow authors to introduce a genuinely new relationship type at its first explicit use without editing the Sphinx configuration. This requires an unambiguous authored declaration convention that distinguishes a new type from ordinary prose or a table column containing generic references. Do not silently classify every identifier-containing column as a relationship type. Do not guess equivalence of synonyms, forward/inverse labels or direction; canonicalization needs a deterministic, explicitly defined mechanism. Retain the original label and occurrence provenance, diagnose collisions or ambiguity, and preserve the distinction between typed relationships and generic references. Removing the last valid occurrence must not leave a stale project-local type in a fresh model.

ADR-020 establishes a common declarative relationship vocabulary for package-provided defaults and optional Markdown frontmatter declarations. The same model represents canonical types, directional aliases, optional language annotations and optional directed family restrictions. The first-use declaration convention, type identity, inverse-label handling, optional explicit constraints, cross-project conflict resolution and spelling diagnostics require requirements and design work. Existing controlled predicates and configured extensions remain supported under the current baseline until an approved change specifies migration and compatibility.

Optional discovery of artifact attribute names and values is another candidate. For example, an ordinary table may already contain status, safety classification or priority. Reuse explicitly identifiable native structures instead of mandatory custom artifact containers. Do not infer the meaning, type or allowed values of ordinary columns without a reliable convention. Family-specific schemas and dynamic values are later candidates, not prerequisites for authoring.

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
Source artifacts:          120
Covered artifacts:         117
Uncovered artifacts:         3
Coverage:                97.5%
Required coverage:      100.0%
FAIL
```

Proposed exit-code contract: zero means the criterion is satisfied; one means a valid evaluation did not satisfy it; two means invalid arguments, incompatible or invalid report, or inability to perform the evaluation. Machine-readable evaluation output is an additional candidate. Exact exit codes and multiple-check composition require verification.

Coverage counts unique source artifacts with at least one qualifying target, not the number of occurrences or edges. Explicitly select relationship type and direction, artifact sets, project/branch scope and (for multi-hop analysis) allowed path semantics. Compare exact values before display rounding. Report the numerator, denominator and uncovered set. Distinguish an empty selection from complete coverage; missing data or failed evaluation must not pass silently. Define how unresolved edges and cached or external information affect a criterion.

A verification relationship is evidence of a declared trace, not evidence that a test passed. Actual execution metrics require authoritative test results with their own provenance.

## Locally parameterized document views

Following the flexible Melexis approach, request a report where it is needed in the document. Options on a directive describe the selection, traversal and presentation without adding global settings or annotations to every artifact. Specialized markup for a generated view is acceptable: it is not specialized markup for the original engineering information.

Illustrative matrix and list syntax, not the current guaranteed interface:

````markdown
```{trace-matrix} Requirements verification
:source: SWR
:target: TC
:relationship: verified_by
:statistics:
```

```{trace-list} Uncovered software requirements
:source: SWR
:target: TC
:relationship: verified_by
:uncovered:
```

```{trace-explorer}
:family: SWR, TC
:view: matrix
```
````

CLI options and directive arguments share the same selection vocabulary and semantics. Shared concepts include source and target selection, relationship type/direction, traversal depth/path, uncovered artifacts, sorting and minimum coverage. A presentation directive may have view-specific options, while the independent reader may have machine-output and exit-status options. Reuse current directives and their semantics where possible; review compatibility before changing public names. Do not introduce a proprietary query language until actual use cases justify it.

An optional document-local coverage check could use the common evaluator and report a Sphinx diagnostic; CI thresholds can instead be defined entirely by command-line arguments without modifying the engineering documents. The interactive HTML explorer is elaborated in the [traceability explorer concept](10-traceability-explorer.md). It should use tables, cards, trees and matrices rather than 2D node-edge diagrams; the example directive is only a candidate.

## Candidate capabilities

The following opportunities should be evaluated for value, feasibility and philosophical compatibility before requirements are approved.

| Candidate                                       | Inspiration           | Fit                    | Suggested priority |
| ----------------------------------------------- | --------------------- | ---------------------- | ------------------ |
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

Semantic diff should compare compatible model snapshots: added, changed or retired artifacts; changed direct relationships; newly uncovered artifacts; and potentially impacted downstream artifacts. Distinguish changed content from mere source movement or formatting, and an impact candidate from a proven defect. Preserve revision and branch provenance. Do not silently compare incomplete or incompatible snapshots.

Optional attributes and constraints must preserve natural document authoring. External integrations should consume authoritative information with provenance; prefer a portable interface or companion adapter over managing third-party ALM systems. Never duplicate actual test outcomes in authored documents merely to make them queryable.

## Approaches to avoid

- Mandatory dedicated artifact directives, manually registered families or relationship-type lists, and universal metadata schemas.
- Repeating per-artifact information in configuration files or a separate editable database.
- Automatic engineering claims from arbitrary prose, ordinary table headers, nesting or graphical topology.
- Independent, inconsistent implementations of the same filter or coverage rule in views and the CLI.
- Including generated views in the semantic input, causing self-reinforcing or duplicate traces.
- Large collections of built-in external connectors or general project management features unrelated to Tracey's purpose.
- Placeholder artifacts for unresolved references, artifact transclusion and an AI-specific MCP server; see the [Foam-inspired evolution decisions](10-traceability-explorer.md).

## Adoption process

Use the [development methodology](00-development-methodology.md) and continue to maintain requirements, design decisions, test scenarios and executable tests together. Architecture decisions record the rationale and boundaries; detailed design choices describe how they may be realized; candidate capabilities remain subject to product-owner prioritization and acceptance criteria. No candidate becomes a first-release requirement merely by appearing here.

Start with representative fixtures for discovery, reporting, coverage and shared query semantics. Test unknown or conflicting relationship declarations, repeated discovery, removal and incremental/parallel equivalence; report validity, schema versions and external provenance; empty selections, directional coverage, duplicate edges and invalid reports; CLI exit status and equality with document views. Review actual HTML/PDF views and verify that reports and evaluations are deterministic independently of the presentation builder.
