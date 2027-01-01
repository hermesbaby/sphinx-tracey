# Engineering workflows and practices

## Engineering workflows

A traceable design begins with the engineering claims you need to make, not with a centrally configured item metamodel. Start with a need, refine it into requirements, document realization and decisions, and describe how the requirements are verified. The following independent example uses ordinary heading and paragraph scopes; every identifier is defined exactly once.

~~~markdown
# Access control design

^NEED-001 Prevent unauthorized access.

^SYS-001 Authenticate the operator. Satisfies NEED-001.

^SW-001 Check the operator credential before use. Derives from SYS-001.

^DES-001 Credential check design. Satisfies SW-001.

^IMPL-001 Credential-check module. Implements DES-001.

^TEST-001 Check rejection of an invalid credential. Verifies SW-001.

^RISK-001 Unauthorized measurement.

^CTRL-001 Refuse unauthorized requests. Mitigates RISK-001.

^BUG-001 Rejected request was logged incorrectly.

^CHG-001 Correct logging on rejection. Fixes BUG-001.
~~~

The named items and controlled sentences express direct engineering claims. A test definition does not show that the test was run; a risk control declaration does not prove that the control is effective. Use separate evidence items or your existing test and risk records to substantiate those claims. These patterns support traceability in systems and software engineering and risk management; they do not certify compliance with a process assessment or regulatory standard.

Use incoming and outgoing views to inspect links before a change. If a changed requirement has no directly linked verification item, add or correct the authored relationship only if it reflects a real verification plan. Use a multi-hop report or CLI query to follow further direct relationships.

### A complete verification and review example

Install sphinx-tracey to run this independent two-file project. It demonstrates explicit claims, a custom neutral review heading, direct verification coverage and generated views. Family names and coverage constraints do not prove test execution or success. Create `conf.py`:

~~~python
extensions = ["sphinx_tracey"]
project = "Verification example"
myst_enable_extensions = ["deflist"]
tracey_vocabulary = {
    "inline": """
relationships:
  reviews:
    forward: reviews
    inverse: is reviewed by
    neutral: Review link
    families: {source: AUDIT, target: REQ}
  verifies:
    families: {source: TC, target: REQ}
""",
}
tracey_constraints = [
    {"family": "REQ", "direction": "incoming", "type": "verifies", "min": 1},
]
~~~

Create `index.md`:

~~~markdown
# Verification example

## Requirements ^DOC-001

^REQ-001 Start safely
: The rationale is documented in AUDIT-001.

^REQ-002 Stop safely
: The device shall stop when requested.

## Startup test ^TC-001

The test uses the standard startup sequence. Verifies REQ-001 and REQ-002.
REQ-001 is verified by TC-001.

## Additional tests

| ID      | Description | Verifies |
| ------- | ----------- | -------- |
| ^TC-002 | Stop test   | REQ-002  |

## Reviews

| ID         | Description | Review link |
| ---------- | ----------- | ----------- |
| ^AUDIT-001 | Risk review | REQ-001     |

~~~

Append the direct verification coverage views to `index.md`:

~~~markdown
## Direct verification coverage

```{tracey-index}
:family: REQ
:columns: id, title, incoming
:type: verifies
```

```{tracey-matrix}
:rows: REQ
:columns: TC
:type: verifies
:direction: incoming
```
~~~

Build the project and export its semantic model separately:

~~~bash
sphinx-build -b html -W . _build/html
sphinx-build -b tracey -W . _build/tracey
~~~

The index lists incoming verification relationships for each requirement. The matrix has requirements as rows and tests as columns: three marked cells, with one and two incoming verification relationships respectively. A repeated declaration of the same source/type/target adds evidence, not another edge or an additional coverage count. The neutral review heading has exactly one valid orientation because the configured pair is AUDIT to REQ. The generic rationale mention is independent of that review relationship. The document section contains the requirements but does not add semantic containment edges. Open `_build/tracey/index.tracey.json` to inspect `items`, `occurrences`, `relationships` and `diagnostics`.

The coverage rule is optional and project-specific. It counts unique direct relationships of the selected type for locally defined items in the configured family. By default the direction is incoming, the type is `references`, the minimum is one, and severity is warning. Use `max` for an upper bound and `"severity": "error"` when specifying a stricter project policy in Python configuration. An absent `max` means no upper bound. Changing the content to remove all verification declarations targeting the second requirement makes the constraint fail; a generic mention of that requirement or an indirect path does not satisfy the rule. A strict build treats warnings as failures as well. A family without a local item causes a warning, because the constraint would check nothing. This is a declared-link completeness check, not an execution or compliance certificate.

### Using generated relationship views

All Tracey directives use the `tracey-` prefix. The following directives work with direct relationships in the effective model. Their options belong to each invocation, not to a global view catalog.

| Directive        | Purpose                                                               |
| :--------------- | :-------------------------------------------------------------------- |
| `tracey-index`   | Table of selected items, with optional incoming/outgoing links.       |
| `tracey-list`    | Compact linked item list.                                             |
| `tracey-matrix`  | Direct edges between two sets of item families.                       |
| `tracey-next-id` | Next available number per numbered family (not an allocation action). |

For index and list views, filter by `:family:`, `:id:` (glob patterns), `:document:` (Sphinx document names or glob patterns without file extensions), `:scope:`, `:within:` or `:exclude-within:`. The latter two select descendants of an identified item, not the item itself. Use `:sort: id` (default natural identifier order) or `:sort: document` and `:external:` to include external inventory items. For an index, `:columns:` accepts `id`, `title`, `document`, `family`, `scope`, `outgoing`, `incoming` and `provenance`; the last column exposes graphical occurrence locations. The optional `:type:` filter selects relationship keys for incoming/outgoing links, not items.

For a matrix, specify `:rows:` and `:columns:` as comma-separated [family selectors](../04-reference/04-generated-views.md#family-selectors), such as `REQ` for numbers or `STK:*` for names. Row filters (except `:family:`) follow the index/list options; column selection uses the column families and external-visibility flag. `:direction: outgoing` (default) counts row-to-column edges; incoming counts column-to-row edges. `:type:` limits matching edges. An intersection mark means at least one selected direct relationship exists, with totals counting marked cells. No matrix cell or generated link constitutes new authored evidence. The multi-hop reports and standalone CLI quality gates use the same direct-edge evidence. The HTML explorer offers interactive, read-only navigation over the same effective model.

For more examples with real project items, inspect the [generated views of the binder](../../05-development-and-maintenance/02-generated-views.md).

### Troubleshooting authored relationships

| Symptom or diagnostic                      | What to check                                                                                         |
| :----------------------------------------- | :---------------------------------------------------------------------------------------------------- |
| `undefined_reference`                      | Match the exact defined spelling, case and delimiters; check the selected inventory.                  |
| No typed relationship, only a generic edge | Write a complete supported predicate sentence or typed cell; avoid qualifiers and protected contexts. |
| `missing_subject`                          | Put an implicit declaration inside an identified scope or explicitly name its subject.                |
| `ambiguous_predicate`                      | Use a forward/inverse phrase or configure exactly one valid source/target family orientation.         |
| `relationship_conflict`                    | Check the typed header, written predicate direction and configured canonical family pair.             |
| `invalid_relationship_cell`                | Use a complete declaration, bare full target IDs joined additively, or an empty cell.                 |
| `constraint_violation`                     | Inspect incoming/outgoing links of the selected direct type; correct missing or excess declarations.  |
| External item resolves but cannot link     | Check published destinations and the selected project/branch snapshot; do not invent URLs.            |

An unsafe or rejected declaration may leave resolved generic occurrences but cannot create the claimed typed edge. Unknown unrelated text does not become an item or edge; a similar identifier is only a suggestion. The JSON diagnostics and authored occurrence evidence help identify the source, and strict Sphinx builds surface the corresponding native diagnostics. Do not suppress a relationship error to make a quality gate appear successful.

## Recommended authoring practices

- Use stable, meaningful identifiers. Define each item once and keep its identity when moving or renaming files or headings. Choose globally distinct identifiers when distributing projects.
- Prefer definition lists for short ID-and-description records, tables for records with multiple attributes, headings for substantial items, and list items for naturally hierarchical collections. Use the structure that reads naturally without Tracey.
- Write an explicit controlled relationship when making an engineering claim; use a bare reference for a contextual mention. Structural containment is not an engineering relationship.
- Keep evidence, test execution and conclusions distinct from declared links. A coverage constraint can check declared-link completeness but cannot certify engineering evidence.
- Keep the authored document as the source of truth. Generate matrices, indexes and reports; do not copy rendered output back as independent evidence.
- Save files before allocation, review the dry run and diff, and preserve retired identifiers when their slots must remain unavailable. Avoid autonomous allocation from independent branches without coordinating IDs before integration.
- In a docs-as-code workflow, run a strict HTML build and diagnostic export in CI. Use warnings to find gaps, not to justify suppressing them. Do not treat stale inventory or an incomplete model as project-wide coverage.
- Design diagrams for people first; add existing exact identifiers to visible labels to link the surrounding documentation. Do not place definition requests in diagrams or generated data.

The [user reference](../04-reference/index.md) provides the complete examples for syntax, views, allocation and diagnostics.

See [ideas and impulses](../03-engineering-practices/01-ideas-and-impulses.md) for suggestions beyond authoring, such as recording approvals by engineers and stakeholders.

## Data-driven documentation

Tracey supports a bounded native [sphinxcontrib.datatemplates](https://pypi.org/project/sphinxcontrib.datatemplates/) integration. Eligible content rendered from templates and data may contain completed item definitions, bare references and typed relationships just like native document structures. Only the incorporated result is inspected, not unused data fields or template source. Data and templates are read-only to Tracey; use completed IDs in rendered definitions, because zero-suffix allocation cannot write back through a template. Tracey's own generated indexes and diagram reference-only rules remain unchanged. The supported versions and exact integration behavior are recorded by EXP-12. If a Python data module changes while cached by a persistent Sphinx process, restart Sphinx. Tracey rejects stale semantic observations rather than reloading or independently executing the module. Separate normal Sphinx CLI builds observe changed local module files.
