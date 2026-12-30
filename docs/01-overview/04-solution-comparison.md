# Choosing a Sphinx traceability extension

**DR;TL:** All three extensions bring engineering traceability into docs-as-code. sphinx-tracey discovers items in naturally authored documents; the Melexis extension focuses on explicit items, relationships and coverage; Sphinx-Needs provides a configurable engineering information model. Choose according to the source of truth, preferred authoring workflow, required validation and reporting, integration needs, and acceptable implementation maturity.

This document is an informative comparison and selection guide, dated 2026-12-27. It records the design discussion behind Tracey's positioning, not new software requirements or an endorsement by the other projects. The comparison is based on their published documentation and Tracey's current specification and continuation ledger, not a controlled benchmark or independent execution of all three extensions.

## Philosophies

The descriptions below are interpretations of the projects' design choices, not official statements by their maintainers.

### sphinx-tracey: document-centric

Engineering documentation already contains valuable information. Make that information identifiable, traceable and analyzable without fundamentally changing how it is authored.

The document is primary; the item graph is derived from the document and its incorporated resources. Authors communicate engineering knowledge in ordinary headings, paragraphs, lists, tables and figures. The extension adds a semantic layer through minimal, explicit conventions.

**Guiding question:** How can naturally authored engineering documentation become traceable?

**Motto:** Write naturally. Identify explicitly. Trace automatically.

### Melexis: relationship-centric

Engineering items require explicit identities and relationships so that completeness, coverage and consistency can be demonstrated.

Items and relationships are central. Authors define items using a generic directive and declare relations between them. The extension maintains reverse relations and generates evidence about coverage, allocation and verification.

**Guiding question:** How can we establish and demonstrate sufficient traceability between engineering items?

**Motto:** Identify. Relate. Verify coverage.

### Sphinx-Needs: model-centric

Engineering information consists of structured, typed and interconnected objects that can be defined, validated, queried, transformed and visualized.

The information model is central. Authors create typed objects with identifiers, fields and relationships. Documents are both an authoring medium and a representation of these objects. The framework provides configurable schemas, queries and output views.

**Guiding question:** How can we establish a comprehensive engineering information management system using Sphinx?

**Motto:** Model once. Validate systematically. Represent many ways.

| Aspect                        | sphinx-tracey                     | Melexis                       | Sphinx-Needs                    |
| :---------------------------- | :-------------------------------- | :---------------------------- | :------------------------------ |
| First-class entity            | Document structure / item         | Item / relationship           | Typed information object        |
| Main motivation               | Accessible traceability           | Traceability assurance        | Information management          |
| Source of semantics           | Authoring conventions             | Explicit declarations         | Configurable model              |
| Typical workflow              | Author, identify, derive          | Define, relate, check         | Model, instantiate, query       |
| Role of documents             | Primary information source        | Container of identified items | Authoring medium and model view |
| Primary author responsibility | Communicate engineering knowledge | Establish item relations      | Populate the information model  |
| Primary tool responsibility   | Discover and derive               | Connect and check             | Manage and represent            |

All three share the docs-as-code paradigm. They can be characterized as document-centric docs-as-code, traceability-as-code, and engineering-information-model-as-code, respectively. These are complementary emphases rather than mutually exclusive categories.

```{figure} ../_figures/authoring-paradigms.drawio.svg
:alt: Three side-by-side panels. Sphinx-Needs shows information cards; mlx.traceability shows interconnected items; sphinx-tracey shows continuous prose with explicit identifiers, highlighted with a teal border.

The three authoring paradigms: information model first, items and relationships first, and document first.
```

## A second structure beside the document

Sphinx already structures a text into documents, sections, paragraphs, lists and tables. The three extensions relate to this structure in different ways:

| Task                       | sphinx-tracey                                 | Melexis                                              | Sphinx-Needs                   |
| :------------------------- | :-------------------------------------------- | :--------------------------------------------------- | :----------------------------- |
| Define an item             | Identifier on an existing structural element  | Item directive                                       | Directive for each need type   |
| Define a typed link        | Controlled sentence or table cell             | Option of the item directive or a separate directive | Option of the need directive   |
| Make finished text an item | Add an identifier; the text stays where it is | Move the text into a directive                       | Move the text into a directive |

With directives, the author maintains two structures: the document for the reader, and the items and links for the tool. The section around a directive is not the item. The gain is an explicit object with its own fields, options and rendering. The cost is a repeated decision about which text belongs to the document and which belongs to the item.

Tracey uses the first structure for both purposes. The trade-off is that its item metadata is limited, and that authors express links with a controlled vocabulary.

```{figure} ../_figures/auditor-second_world.drawio.svg
:alt: With directives, items and links exist beside the document structure. With Tracey, the paragraphs and sections themselves are the items.

Two worlds or one. The document-centric approach has no separate item structure in the source.
```

## A section is an item, rather than containing an item

The originating author's preference is to preserve the train of thought carried by the headings, surrounding prose, rationale, tables and figures. A model-centric representation can provide valuable bidirectional metadata and structured field validation, but repeated object cards may interrupt continuous reading. The preferred authoring experience is a stakeholder-specific evaluation, not a claim that the established extensions cannot meet other workflows.

```{figure} ../_figures/auditor-three_starting_points.drawio.svg
:alt: Three approaches begin with a model, items and relations, or the document itself.

Different starting points for engineering documentation.
```

```{figure} ../_figures/auditor-holds_or_is.drawio.svg
:alt: A section contains an item object in one approach, while the section itself is the item in the document-centric approach.

A section can be the identified engineering item, including its scope.
```

```{figure} ../_figures/auditor-cards_and_text.drawio.svg
:alt: The same fictional alarm example shown as model-centric cards and as continuous engineering prose.

Cards present metadata at each item; continuous prose preserves narrative flow.
```

The [stakeholder specification](../03-specification/01-stakeholder-requirements.md) records the unmet needs that motivate this preference. The illustrations are sourced from the article as attributed there.

## A comparable authoring example

The example requirement and test case are intentionally fictitious. Code fences keep all example identifiers literal in this document.

### Tracey

```markdown
## Authentication ^REQ-001

The system shall authenticate the operator before
starting a measurement.

## Authentication test ^TC-001

Verifies REQ-001.

Attempt to start a measurement without authentication.
```

A regular Markdown table can also directly contain item definitions:

```markdown
| ID       | Requirement                  |
| -------- | ---------------------------- |
| ^REQ-001 | Authenticate the operator.   |
| ^REQ-002 | Log authentication failures. |
```

The example requires neither a custom item container nor prior declaration of identifier families. A bare identifier mention is a generic reference; a recognized explicit predicate establishes a typed relationship. Containment alone does not establish an engineering relationship.

### Melexis

```rst
.. item:: REQ-001 Authentication

   The system shall authenticate the operator before
   starting a measurement.

.. item:: TC-001 Authentication test
   :validates: REQ-001

   Attempt to start a measurement without authentication.
```

An inline reference uses the item role. The item directive is generic; naming patterns, attributes and relationship pairs are configured as needed.

### Sphinx-Needs

The example assumes configured need types and a tests link type.

````markdown
```{req} Authentication
:id: REQ-001
:status: approved

The system shall authenticate the operator before
starting a measurement.
```

```{test} Authentication test
:id: TC-001
:tests: REQ-001
:status: open

Attempt to start a measurement without authentication.
```
````

An inline reference uses the need role. Compact list-based authoring is also possible through `list2need`; it creates need objects from a specially declared list rather than recognizing items in arbitrary native document structures.

## Functional comparison

The following matrices describe the documented approaches, not a certification or exhaustive test result. For Tracey, **Target** denotes behavior in the specified baseline (possibly already implemented); acceptance is tracked in the [continuation ledger](../05-development-and-maintenance/08-evidence-ledger/index.md). **Yes** denotes documented native or configured functionality in the other extensions. **Partial** means a restricted, indirect or alternative mechanism; **Not identified** means no directly comparable native mechanism was identified in the reviewed sources, not that custom implementation is impossible.

### Authoring and identity

| Capability                                        | Tracey        | Melexis                                | Sphinx-Needs                     |
| :------------------------------------------------ | :-----------: | :------------------------------------- | :------------------------------- |
| Explicit identifiers and duplicate detection      | Target        | Yes                                    | Yes                              |
| Identifier families                               | Inferred      | Naming conventions                     | Configured types / prefixes      |
| Sequential allocation into authored source        | Target        | Not identified                         | Not identified                   |
| Automatically generated hash IDs                  | Not specified | Not identified                         | Yes                              |
| Similar identifier / typo suggestions             | Target        | Not identified                         | Not identified                   |
| Define native headings, paragraphs and table rows | Target        | Directive-oriented                     | Directive-oriented               |
| Identify native list / glossary entries           | Target        | Directive-oriented                     | Partial (list conversion)        |
| Define items in local CSV tables                  | Target        | Not identified                         | Import / conversion alternatives |
| Read references from authored diagram labels      | Target        | Not identified                         | Not identified                   |
| Custom item attributes                            | Limited       | Regex-validated strings                | Strongly typed fields            |
| Per-type attribute schemas                        | Not specified | Partial / callbacks                    | Yes                              |
| Native MyST-oriented authoring                    | Target        | RST-oriented; MyST directives possible | MyST directives supported        |

### Relationships, validation and analysis

| Capability                                            | Tracey        | Melexis                         | Sphinx-Needs                     |
| :---------------------------------------------------- | :-----------: | :------------------------------ | :------------------------------- |
| Explicit typed relationships and reverse relations    | Target        | Yes                             | Yes                              |
| Bare identifier references and backlinks              | Target        | Explicit roles                  | Explicit roles                   |
| Controlled relationship declarations in prose / cells | Target        | Directive options               | Directive options                |
| Relationship direction / type constraints             | Target        | Configuration / callbacks       | Yes                              |
| Target-field conditions and typed schema rules        | Limited       | Partial / callbacks             | Yes                              |
| Bulk link creation by query                           | Not specified | Yes                             | Yes                              |
| Unresolved references and strict build warnings       | Target        | Yes                             | Yes                              |
| Missing trace checks                                  | Target        | Yes                             | Yes                              |
| Explicit numeric coverage thresholds                  | Candidate     | Yes                             | Configurable checks              |
| Filtered lists and traceability matrices              | Target        | Yes                             | Yes                              |
| Multi-hop coverage reporting                          | Limited       | Yes                             | Queries / schemas                |
| Generated relationship graphs and charts              | Candidate     | Trees / charts                  | Flows and charts                 |
| JSON export                                           | Target        | Yes                             | Yes                              |
| HTML output                                           | Target        | Yes                             | Yes                              |
| LaTeX / PDF                                           | Target        | Supported with view limitations | Supported; verify required views |

Melexis provides focused matrix coverage evaluation and can warn when a configured threshold is not reached. Sphinx-Needs provides richer fields and relation constraints, including target types, conditional links and schema validation. Tracey's characteristic strength is recognizing the information without requiring special containers for each item.

### Graphical and generated information

Tracey and Sphinx-Needs emphasize opposite directions of integration:

- Tracey reads supported authored graphical resources (PlantUML, Mermaid, SVG and Draw.io) incorporated into documents and derives generic references with source and placement provenance. A document figure caption can identify the owning item. Graphical source is read-only and reference-only: arrows do not imply typed engineering relationships, and labels cannot define or allocate item identifiers.
- Sphinx-Needs can generate PlantUML or Graphviz relationship flow diagrams from filtered need objects. Its reporting and visualization capabilities are broad.
- Melexis concentrates on reporting relationships through lists, matrices, trees and charts.

Both reading authored models and generating derived views can be valuable. For example, a manually arranged architecture diagram can express a specific viewpoint better than an automatically laid-out graph; a generated graph can expose relationships an author did not choose to draw.

Tracey also specifies read-only semantic observation of incorporated templated documentation and eligible embedded reStructuredText and local CSV sources. Refer to the [user guide](../02-user-documentation/01-user-guide/index.md) for precise support boundaries and the continuation ledger for acceptance evidence.

### Distributed information and ecosystem

| Capability                                       | Tracey            | Melexis                    | Sphinx-Needs                              |
| :----------------------------------------------- | :---------------: | :------------------------- | :---------------------------------------- |
| Local project traceability                       | Target            | Yes                        | Yes                                       |
| External item links                              | Target            | Yes                        | Yes                                       |
| External items in model analysis                 | Target            | Partial                    | Yes                                       |
| Git-backed shared inventory                      | Target            | Not identified             | External pipeline possible                |
| Automatic same-branch / default-branch selection | Target            | Not identified             | Explicit source and version configuration |
| Offline inventory cache                          | Target            | Not identified             | Local JSON source alternative             |
| Explicit external version / namespace selection  | Limited           | External links             | Yes                                       |
| External service integration                     | Limited           | Checklist / external links | Services and companion extensions         |
| Verification result reporting                    | Limited           | Yes                        | Companion extensions / model queries      |
| Dynamic field computation                        | Limited           | Callbacks                  | Native dynamic functions                  |
| License                                          | MIT               | GPL-3.0                    | MIT                                       |
| Maturity at comparison date                      | Pre-first-release | Established                | Established                               |

Tracey specifies automatic synchronization with a Git-backed inventory, deriving project identity and branch from the project environment. It selects a matching external branch snapshot or the external project's default branch, not a per-item fallback. Validated committed revisions can publish snapshots; uncommitted changes remain local. The effective inventory requires globally unambiguous exact IDs.

Sphinx-Needs combines JSON exchange with explicit external-project source, version and prefix/namespace configuration. This can be preferable when integrating independently released projects with overlapping identifiers. Melexis provides configurable external links and supports retrieving pull/merge request checklist statuses.

License labels are descriptive, not legal advice. Check the actual license and dependencies for the intended distribution model.

## Selection guide

Select the extension according to the engineering workflow rather than the number of features.

### Start with the source of truth

- **Choose Tracey** if the natural engineering document is the authoritative source, with existing requirements tables, architectural sections, diagrams and test descriptions that should remain readable and useful outside Sphinx. Accept that release-grade verification is still outstanding.
- **Choose Melexis** if explicitly defined items, relationships, verification coverage and matrix-based evidence are the central needs, and a directive-based authoring style fits the team.
- **Choose Sphinx-Needs** if the authoritative information should be a structured, typed model, with fields, statuses, configurable schemas, rich queries, calculated values, dashboards and integration into an information-management ecosystem.

### Match common scenarios

| Scenario                                                  | Recommended starting point | Main reason                                               |
| :-------------------------------------------------------- | :------------------------- | :-------------------------------------------------------- |
| Existing Markdown architecture and requirements documents | Tracey                     | Native structures and low migration overhead              |
| Markdown tables shared in GitHub and ordinary editors     | Tracey                     | Minimal markup and portable source                        |
| Authors maintain diagrams with engineering identifiers    | Tracey                     | Source-based reference extraction target                  |
| Several Git repositories on feature and release branches  | Tracey / Needs             | Automatic branch policy versus explicit version selection |
| Verification-driven embedded software project             | Melexis                    | Focused relationships and coverage matrices               |
| Review checklists in pull / merge requests                | Melexis                    | Documented checklist integration                          |
| Formal information schemas with mandatory typed fields    | Needs                      | Type-specific field and relationship validation           |
| Complex reports and generated relationship graphs         | Needs                      | Rich filtered views and graph generation                  |
| Existing ALM services and test-data integration           | Needs                      | Extensible integration ecosystem                          |
| Immediate production deployment with established releases | Melexis / Needs            | Tracey has not reached first-release acceptance           |

### Evaluate mandatory criteria before preferences

For a procurement or tool-selection exercise, first set non-negotiable criteria (for example license, supported Sphinx versions, output formats, offline operation, integration and production maturity). Eliminate candidates that cannot meet those criteria instead of averaging a blocking defect into a general feature score.

Then compare the remaining candidates on:

1. Authoring friction: amount of specialized syntax and configuration, migration cost, and ease of reviewing source changes.
2. Model expressiveness: item types, metadata, explicit relationships, constraints and required reports.
3. Distributed collaboration: identifier uniqueness, branch and version selection, offline builds and reproducibility.
4. Assurance: diagnostics for duplicates, missing targets and missing traces, coverage policy, repeatability and independent verification.
5. Ecosystem and lifecycle: supported versions, package availability, maintenance, dependencies and migration or exit cost.

### Run a representative pilot

Use the same small but representative engineering project for each candidate: a stakeholder requirement, derived system and software requirements, allocated components, a verification case and a result. Include a deliberately missing relationship, a duplicate ID and an unresolved target. Add a table and a diagram, a second repository, and one changed item on a release or feature branch.

Record time to author, review and correct each document; configuration needed; diagnostics; resulting HTML/PDF and machine-readable data; cross-repository behavior; and CI execution results. Inspect outputs and actual link destinations rather than relying on successful builds alone. Evaluate candidate-specific workarounds and the cost of maintaining them.

For regulated engineering, none of these extensions alone establishes compliance or makes a test result valid. Confirm the intended usage, validation, configuration management, review processes and evidence under the organization's applicable quality and regulatory requirements.

## Tracey's strategic design principles

The comparison suggests that Tracey's identity is not a smaller imitation of Sphinx-Needs. It is a semantic layer over natural engineering documents.

1. **Human-first documentation.** Engineering documentation primarily communicates knowledge between people.
2. **Traceability by enrichment.** Traceability enriches documentation rather than dictates its structure.
3. **Minimal intrusion.** Introduce only the syntax necessary to express information that cannot otherwise be determined unambiguously.
4. **Explicit semantics over implicit assumptions.** The tool does not infer typed engineering relationships from proximity, containment, arbitrary prose or graphical arrows.
5. **Convention over configuration.** Do not redundantly configure information already present in documents or the development environment.
6. **Single source of truth.** Generate registries, relationship graphs, views and inventories from authoritative engineering sources and incorporated resources.
7. **Tool independence and openness.** Documentation should remain useful, readable and maintainable without Tracey.

**Traceability should serve engineering. Engineering should not have to serve the traceability tool.**

The strategic direction is to increase semantic and analytical capabilities while retaining natural document authoring. Prefer placing necessary complexity in the extension instead of imposing it on the documents.

## Ideas for future evaluation

The following opportunities were identified in the comparison. They are **candidates for requirements elicitation**, not approved scope, a release commitment, or a replacement for the existing requirements, design and verification process.

| Candidate                                                     | Inspiration           | Suggested priority |
| :------------------------------------------------------------ | :-------------------- | :----------------: |
| Explicit coverage thresholds suitable for CI                  | Melexis               | High               |
| Multi-hop traceability matrices and gap statistics            | Melexis               | High               |
| Generated relationship graphs complementing authored diagrams | Sphinx-Needs          | High               |
| Semantic diff of model snapshots across revisions             | Both ecosystems / Git | High               |
| Filter and query language for reports                         | Sphinx-Needs          | Medium             |
| Verification result integration                               | Both                  | Medium             |
| Optional structured item metadata                             | Both                  | Medium             |
| Declarative family-specific validation schemas                | Sphinx-Needs          | Medium             |
| Dynamic status calculation / rich object layouts              | Sphinx-Needs          | Low                |

A semantic diff could identify added and retired items, modified contents, changed relationships, lost coverage and potentially affected downstream items instead of merely comparing Markdown lines. A coverage policy could check stakeholder-to-system refinement, allocation to components, software verification and risk-control traceability. Keep actual verification success distinct from the presence of a relationship.

Any adoption must be worked through the [development methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html), approved requirements and design decisions, and objective verification. It should preserve the document-centric design philosophy unless the product owner explicitly decides otherwise.

For the architectural direction, compatibility criteria and candidate-feature design, see the [evolution strategy](../06-evolution/01-evolution-strategy.md).

## Sources and limitations

- [sphinx-tracey repository](https://github.com/hermesbaby/sphinx-tracey), especially the [user guide](../02-user-documentation/01-user-guide/index.md), [software requirements](../03-specification/02-software-requirements.md), [software design](../03-specification/03-software-design/index.md) and [continuation ledger](../05-development-and-maintenance/08-evidence-ledger/index.md).
- [Melexis repository](https://github.com/melexis/sphinx-traceability-extension), [configuration](https://melexis.github.io/sphinx-traceability-extension/configuration.html) and [usage](https://melexis.github.io/sphinx-traceability-extension/usage.html).
- [Sphinx-Needs repository](https://github.com/useblocks/sphinx-needs), [tutorial](https://sphinx-needs.readthedocs.io/en/stable/tutorial.html), [need items](https://sphinx-needs.readthedocs.io/en/latest/directives/need.html), [schema validation](https://sphinx-needs.readthedocs.io/en/latest/schema/), [configuration](https://sphinx-needs.readthedocs.io/en/stable/configuration.html), [list-based authoring](https://sphinx-needs.readthedocs.io/en/latest/directives/list2need.html), [filtering](https://sphinx-needs.readthedocs.io/en/latest/filter.html), [builders](https://sphinx-needs.readthedocs.io/en/latest/builders.html) and [services](https://sphinx-needs.readthedocs.io/en/stable/services/index.html).

The external documentation is evolving; confirm version-specific capabilities and supported dependency matrices before a final tool decision. Tracey's target behavior and implementation evidence must not be conflated. The current normative binder and continuation ledger, rather than this comparison, govern its requirements and release status.
