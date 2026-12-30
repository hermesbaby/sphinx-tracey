# Choosing a Sphinx traceability extension

**DR;TL:** Choose Tracey if the document comes first, mlx.traceability by Melexis if items and coverage come first, and Sphinx-Needs if a structured information model comes first. All three bring engineering traceability into docs-as-code.

Informative comparison. The entries for the other extensions date from 2026-12-27 and rely on their published documentation, not on a benchmark. The entries for Tracey were updated on 2026-12-30 against its implementation and automated tests. The characterizations are interpretations, not statements by the other projects.

## Philosophies

```{figure} ../_figures/authoring-paradigms.drawio.svg
:alt: Three side-by-side panels. Sphinx-Needs shows information cards; mlx.traceability shows interconnected items; sphinx-tracey shows continuous prose with explicit identifiers, highlighted with a teal border.

The three authoring paradigms: information model first, items and relationships first, and document first.
```

| Aspect                     | sphinx-tracey                                 | Melexis                                              | Sphinx-Needs                             |
| :------------------------- | :-------------------------------------------- | :--------------------------------------------------- | :--------------------------------------- |
| Guiding idea               | Make naturally written documents traceable    | Demonstrate sufficient traceability between items    | Manage engineering information in Sphinx |
| Source of truth            | The document                                  | Declared items and relations                         | A configurable, typed model              |
| Define an item             | Identifier on an existing structural element  | Item directive                                       | Directive for each need type             |
| Define a typed link        | Controlled sentence or table cell             | Option of the item directive or a separate directive | Option of the need directive             |
| Make finished text an item | Add an identifier; the text stays where it is | Move the text into a directive                       | Move the text into a directive           |

These are different emphases, not a ranking.

## A second structure beside the document

With directives, the author maintains two structures: the document for the reader, and the items and links for the tool. The gain is an explicit object with its own fields, options and rendering. The cost is a repeated decision about which text belongs to the document and which belongs to the item.

Tracey uses the document structure for both purposes. The cost is that items have no typed fields, and that authors express links with a controlled vocabulary.

```{figure} ../_figures/auditor-second_world.drawio.svg
:alt: With directives, items and links exist beside the document structure. With Tracey, the paragraphs and sections themselves are the items.

Two worlds or one. The document-centric approach has no separate item structure in the source.
```

```{figure} ../_figures/auditor-cards_and_text.drawio.svg
:alt: The same fictional alarm example shown as model-centric cards and as continuous engineering prose.

Cards present metadata at each item; continuous prose preserves narrative flow.
```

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

The example requires neither a custom item container nor prior declaration of identifier families. The row of an ordinary Markdown table can also be an item. A bare identifier mention is a generic reference; a recognized explicit predicate establishes a typed relationship. Containment alone does not establish an engineering relationship.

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

**Yes** denotes native or configured functionality. **Partial** means a restricted, indirect or alternative mechanism. **No** means that Tracey does not provide the capability. **Not identified** means that the reviewed sources show no directly comparable native mechanism, not that a custom implementation is impossible.

For Tracey, **Yes** means implemented and covered by automated tests. It does not anticipate the acceptance of the first production release, which the [current project status](../05-development-and-maintenance/05-current-status.md) records.

### Authoring and identity

| Capability                                        | Tracey        | Melexis                                | Sphinx-Needs                     |
| :------------------------------------------------ | :------------ | :------------------------------------- | :------------------------------- |
| Explicit identifiers and duplicate detection      | Yes           | Yes                                    | Yes                              |
| Identifier families                               | Yes, inferred | Naming conventions                     | Configured types / prefixes      |
| Sequential allocation into authored source        | Yes           | Not identified                         | Not identified                   |
| Automatically generated hash IDs                  | No            | Not identified                         | Yes                              |
| Similar identifier / typo suggestions             | Yes           | Not identified                         | Not identified                   |
| Define native headings, paragraphs and table rows | Yes           | Directive-oriented                     | Directive-oriented               |
| Identify native list / glossary entries           | Yes           | Directive-oriented                     | Partial (list conversion)        |
| Define items in local CSV tables                  | Yes           | Not identified                         | Import / conversion alternatives |
| Read references from authored diagram labels      | Yes           | Not identified                         | Not identified                   |
| Custom item attributes                            | No            | Regex-validated strings                | Strongly typed fields            |
| Per-type attribute schemas                        | No            | Partial / callbacks                    | Yes                              |
| Native MyST-oriented authoring                    | Yes           | RST-oriented; MyST directives possible | MyST directives supported        |

### Relationships, validation and analysis

| Capability                                            | Tracey | Melexis                         | Sphinx-Needs                     |
| :---------------------------------------------------- | :----- | :------------------------------ | :------------------------------- |
| Explicit typed relationships and reverse relations    | Yes    | Yes                             | Yes                              |
| Bare identifier references and backlinks              | Yes    | Explicit roles                  | Explicit roles                   |
| Controlled relationship declarations in prose / cells | Yes    | Directive options               | Directive options                |
| Relationship direction / type constraints             | Yes    | Configuration / callbacks       | Yes                              |
| Target-field conditions and typed schema rules        | No     | Partial / callbacks             | Yes                              |
| Bulk link creation by query                           | No     | Yes                             | Yes                              |
| Unresolved references and strict build warnings       | Yes    | Yes                             | Yes                              |
| Missing trace checks                                  | Yes    | Yes                             | Yes                              |
| Explicit numeric coverage thresholds                  | Yes    | Yes                             | Configurable checks              |
| Filtered lists and traceability matrices              | Yes    | Yes                             | Yes                              |
| Multi-hop coverage reporting                          | Yes    | Yes                             | Queries / schemas                |
| Generated relationship graphs and charts              | No     | Trees / charts                  | Flows and charts                 |
| JSON export                                           | Yes    | Yes                             | Yes                              |
| HTML output                                           | Yes    | Yes                             | Yes                              |
| LaTeX / PDF                                           | Yes    | Supported with view limitations | Supported; verify required views |

### Graphical and generated information

Tracey and Sphinx-Needs work in opposite directions. Tracey reads identifiers from the PlantUML, Mermaid, SVG and Draw.io drawings that you maintain. It treats them as references only and never derives a typed link from an arrow. Sphinx-Needs generates flow diagrams from its objects. Melexis presents relationships as lists, matrices, trees and charts.

For interactive exploration, Tracey offers tables, cards, trees and matrices in HTML instead of generated graphs. See the [traceability explorer](../03-specification/05-interface-specifications/02-traceability-explorer.md).

### Distributed information and ecosystem

| Capability                                       | Tracey                 | Melexis                    | Sphinx-Needs                              |
| :----------------------------------------------- | :--------------------- | :------------------------- | :---------------------------------------- |
| Local project traceability                       | Yes                    | Yes                        | Yes                                       |
| External item links                              | Yes                    | Yes                        | Yes                                       |
| External items in model analysis                 | Yes                    | Partial                    | Yes                                       |
| Git-backed shared inventory                      | Yes                    | Not identified             | External pipeline possible                |
| Automatic same-branch / default-branch selection | Yes                    | Not identified             | Explicit source and version configuration |
| Offline inventory cache                          | Yes                    | Not identified             | Local JSON source alternative             |
| Explicit external version / namespace selection  | Partial (version only) | External links             | Yes                                       |
| External service integration                     | Partial (JSON and CLI) | Checklist / external links | Services and companion extensions         |
| Verification result reporting                    | No                     | Yes                        | Companion extensions / model queries      |
| Dynamic field computation                        | No                     | Callbacks                  | Native dynamic functions                  |
| License                                          | MIT                    | GPL-3.0                    | MIT                                       |
| Maturity at comparison date                      | First release pending  | Established                | Established                               |

Tracey selects one snapshot for each external project: the matching branch, or otherwise the default branch. A tag or commit of the inventory can be selected explicitly. Identifiers must be unique across all connected projects. Sphinx-Needs supports prefixes and explicit versions, which can be preferable for independently released projects with overlapping identifiers.

License labels are descriptive, not legal advice. Check the actual license and dependencies for the intended distribution model.

## Selection guide

- **Choose Tracey** if people read your engineering documents from start to end, and the Markdown should stay useful outside Sphinx. Accept that the first production release is still pending.
- **Choose Melexis** if explicit items, verification coverage and matrix-based evidence are the central needs, and directives fit your team.
- **Choose Sphinx-Needs** if you need typed fields, statuses, schemas, rich queries, dashboards or connections to other engineering tools.

### Match common scenarios

| Scenario                                                  | Recommended starting point | Main reason                                               |
| :-------------------------------------------------------- | :------------------------- | :-------------------------------------------------------- |
| Existing Markdown architecture and requirements documents | Tracey                     | Native structures and low migration overhead              |
| Markdown tables shared in GitHub and ordinary editors     | Tracey                     | Minimal markup and portable source                        |
| Authors maintain diagrams with engineering identifiers    | Tracey                     | References are read from the drawings                     |
| Several Git repositories on feature and release branches  | Tracey / Needs             | Automatic branch policy versus explicit version selection |
| Verification-driven embedded software project             | Melexis                    | Focused relationships and coverage matrices               |
| Review checklists in pull / merge requests                | Melexis                    | Documented checklist integration                          |
| Formal information schemas with mandatory typed fields    | Needs                      | Type-specific field and relationship validation           |
| Generated relationship graphs and charts                  | Needs                      | Rich filtered views and graph generation                  |
| Existing ALM services and test-data integration           | Needs                      | Extensible integration ecosystem                          |
| Immediate production deployment with established releases | Melexis / Needs            | Tracey has not reached first-release acceptance           |

### Run a representative pilot

First exclude candidates that fail a mandatory criterion, such as license, supported Sphinx versions or production maturity. Then model the same small project with each remaining candidate: a need, derived requirements, a verification case, a table, a diagram and a second repository. Include a missing relationship, a duplicate identifier and an unresolved target. Compare the authoring effort, the diagnostics and the actual HTML and PDF output.

None of these extensions alone establishes regulatory compliance or makes a test result valid. Confirm the intended use, tool validation and evidence under your organization's requirements.

Ideas that the other extensions inspired are collected in the [evolution strategy](../06-evolution/01-evolution-strategy.md).

## Sources and limitations

- [sphinx-tracey repository](https://github.com/hermesbaby/sphinx-tracey), especially the [user guide](../02-user-documentation/01-user-guide/index.md), [software requirements](../03-specification/02-software-requirements.md), [software design](../03-specification/03-software-design/index.md) and [continuation ledger](../05-development-and-maintenance/08-evidence-ledger/index.md).
- [Melexis repository](https://github.com/melexis/sphinx-traceability-extension), [configuration](https://melexis.github.io/sphinx-traceability-extension/configuration.html) and [usage](https://melexis.github.io/sphinx-traceability-extension/usage.html).
- [Sphinx-Needs repository](https://github.com/useblocks/sphinx-needs), [tutorial](https://sphinx-needs.readthedocs.io/en/stable/tutorial.html), [need items](https://sphinx-needs.readthedocs.io/en/latest/directives/need.html), [schema validation](https://sphinx-needs.readthedocs.io/en/latest/schema/), [configuration](https://sphinx-needs.readthedocs.io/en/stable/configuration.html), [list-based authoring](https://sphinx-needs.readthedocs.io/en/latest/directives/list2need.html), [filtering](https://sphinx-needs.readthedocs.io/en/latest/filter.html), [builders](https://sphinx-needs.readthedocs.io/en/latest/builders.html) and [services](https://sphinx-needs.readthedocs.io/en/stable/services/index.html).

The external documentation is evolving; confirm version-specific capabilities and supported dependency matrices before a final tool decision. The normative binder and the continuation ledger, not this comparison, govern Tracey's requirements and release status.
