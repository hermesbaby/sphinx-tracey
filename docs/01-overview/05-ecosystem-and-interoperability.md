# Alignment with Foam and Obsidian

**DR;TL:** sphinx-tracey is highly conceptually aligned with Foam and Obsidian: Markdown remains the source of truth, information is connected through identifiers, and a graph is derived from authored content. The shared trailing-caret notation enables partial definition-level interoperability. Tracey deliberately extends structural scopes and uses bare, location-independent references and typed engineering relationships. One repository can serve both the knowledge-management and engineering-documentation workflows, but the tools do not natively derive the same graph.

Informative comparison, 2026-12-27. This document describes the current design and selected implementation evidence, not new requirements, a compatibility guarantee or an independent execution of Foam and Obsidian.

## Conceptual alignment

[Foam](https://foambubble.github.io/) is a developer-oriented knowledge-management tool integrated into VS Code. [Obsidian](https://obsidian.md/) is a Markdown-based interconnected knowledge-management environment. Both allow authors to connect information without maintaining a proprietary database as the source of truth.

Tracey shares their document-centric approach: information is authored naturally, marked with lightweight identifiers and connected into a derived graph. Its focus is engineering item identity, scope, explicit traceability and build-time validation rather than personal note management.

| Dimension                                            | Foam                 | Obsidian             |
| :--------------------------------------------------- | :------------------: | :------------------: |
| Markdown-first authoring and graph-oriented thinking | High                 | High                 |
| Definition syntax                                    | High (shared subset) | High (shared subset) |
| Structural semantics and identity                    | Partial              | Partial              |
| Reference syntax and resolution                      | Low                  | Low                  |
| Native interoperability                              | Limited              | Limited              |

These assessments are qualitative, not numerical compatibility measurements. The tools are complementary rather than competing implementations of the same information model.

## Item definitions and scopes

Both Foam and Obsidian document trailing caret-based block identifiers. Tracey recognizes this convention and extends it with leading anchors when they improve engineering readability.

```markdown
The system shall authenticate the operator. ^REQ-001

- Authenticate the operator. ^REQ-002
- Log authentication failures. ^REQ-003
```

These forms are shared at the definition level; authors should not assume the same link resolution or graph semantics. Tracey also supports a leading anchor, for example:

```markdown
- ^REQ-001 Authenticate the operator.
- ^REQ-002 Log authentication failures.
```

| Definition context                                     | Tracey        | Foam                       | Obsidian                                |
| :----------------------------------------------------- | :-----------: | :------------------------- | :-------------------------------------- |
| Trailing paragraph anchor                              | Yes           | Yes                        | Yes                                     |
| Multiline paragraph                                    | Yes           | Yes                        | Yes                                     |
| Leading paragraph or list-item anchor                  | Yes           | No documented equivalent   | No documented equivalent                |
| Trailing list-item anchor                              | Yes           | Yes                        | Yes                                     |
| Detached trailing whole-list anchor                    | Yes           | Yes (immediately adjacent) | Yes (blank lines)                       |
| Detached whole-blockquote or whole-table anchor        | Yes           | Yes                        | Yes                                     |
| Table-row anchor                                       | Yes           | Not documented             | No                                      |
| Trailing heading caret anchor                          | Whole section | Heading alone              | Not documented; heading links available |
| MyST containers or figures identified by title/caption | Yes           | Not equivalent             | Not equivalent                          |

Specific detached-anchor forms depend on the Markdown structure. In particular, do not assume every tool accepts the same blank-line placement. The safest shared subset is trailing anchors on ordinary paragraphs and list items, using letters, digits and hyphens.

### Heading scopes

```markdown
## Authentication ^REQ-001

The system shall authenticate the operator.

### Rationale

Prevent unauthorized access.

## Logging

The system shall log failed attempts.
```

Foam documents that the caret identifies the heading itself, not the following section. Obsidian provides heading links and section embeds as a separate mechanism. Tracey identifies the whole section, including subordinate content until the next equal or higher heading. An independently identified nested item owns its own references. Containment is metadata, not an inferred engineering edge.

### Identifiers and uniqueness

The common lexical subset uses letters, digits and hyphens, such as `REQ-001`. Tracey additionally permits internal underscores, dots and colons under its lexical grammar. Its numeric allocation rules reserve zero-only suffixes as pending requests; these are not completed items.

Foam and Obsidian typically address a block through its containing note and its block identifier. Tracey requires exact, case-sensitive, globally unambiguous identifiers in its effective inventory. Changing a file name, moving an item to another document, or changing the heading does not change a completed Tracey identity. Automatic family discovery, number allocation and numeric-slot validation are engineering extensions to the shared anchor convention.

## Reference syntax and semantics

Foam and Obsidian use file/heading/block navigation links. Tracey intentionally uses the full bare identifier so that engineering references are independent of file layout.

```markdown
Verifies [[requirements#^REQ-001]].
```

The example is a Foam/Obsidian block link, not a Tracey occurrence. The Tracey alternative is:

```markdown
Verifies REQ-001.
```

Tracey derives a generic reference from a recognized bare identifier. If an eligible declaration uses a recognized predicate, it additionally derives a typed relationship with canonical direction and validated endpoints. Native links, wikilinks and embeds are protected syntax, not alternative Tracey reference forms. A similar concept in Obsidian is an unlinked mention of a note name or alias, but that is not an explicit block link or typed engineering relationship.

| Capability                                     | Foam and Obsidian (native) | Tracey                           |
| :--------------------------------------------- | :------------------------- | :------------------------------- |
| Outgoing links and backlinks                   | Yes                        | Yes                              |
| Interactive note graph                         | Yes                        | No; tables, trees and matrices   |
| Item-level typed edges                         | Not equivalent             | Yes                              |
| Automatic engineering ID allocation            | Not equivalent             | Yes                              |
| Coverage/constraints and traceability matrices | Not equivalent             | Yes                              |
| Shared branch-aware Git inventory              | Not equivalent             | Yes                              |
| Graphical source reference extraction          | Not equivalent             | Yes                              |

The graph of notes and links is useful for navigation and discovery. Tracey's item graph instead distinguishes scope ownership, occurrences and typed edges, including multiple items in a single document. Native capabilities are compared here; community extensions are outside the comparison.

## Using the same repository with Foam and Tracey

Use one canonical set of Markdown files in Git, not a Foam copy and a Sphinx copy. Open the repository (or its documentation subtree) as a VS Code workspace with Foam installed, and use Sphinx with MyST and Tracey to build the same documentation sources.

```text
repository/
├── .vscode/
├── docs/
│   ├── conf.py
│   ├── index.md
│   ├── requirements.md
│   ├── verification.md
│   └── _build/
└── src/
```

For example, the following two files are authored once:

`docs/requirements.md`:

```markdown
# Requirements

The system shall authenticate the operator. ^REQ-001
```

`docs/verification.md`:

```markdown
# Verification

Attempt to start a measurement without authentication.
Verifies REQ-001. ^TC-001
```

The declaration is inside the identified paragraph, so Tracey attributes the reference to the test item. Alternatively use a heading-defined section in Tracey when its larger scope is desired; Foam can navigate to the heading but does not assign the same semantic scope to it.

| Authored form                    | Foam                | Tracey                                   |
| :------------------------------- | :------------------ | :--------------------------------------- |
| `^REQ-001` at end of a paragraph | Block destination   | Item definition                          |
| `REQ-001` in ordinary prose      | Plain text          | Exact item reference when recognized     |
| `[[requirements#^REQ-001]]`      | Block link          | Protected; no trace occurrence           |
| Ordinary Markdown document link  | Document navigation | Native link; no trace occurrence         |
| `Verifies REQ-001.`              | Plain text          | Typed edge if declaration is eligible    |

Foam can navigate the authored documents, recognize compatible trailing identifiers, and maintain its own note links. Tracey builds item-level HTML/PDF navigation, indexes, matrices and structured output. Its bare references are not automatically navigable in Foam, and native MyST directives or Tracey-specific table-row and container anchors may not render identically in Foam's preview.

### Recommended authoring workflow

- Keep Tracey item identifiers and bare engineering references authoritative.
- Prefer the shared trailing-anchor subset when Foam block navigation is desired. Use Tracey's additional placements and scopes where engineering readability benefits.
- Use ordinary Markdown file links for document navigation and reserve them for that purpose. Do not expect them to establish Tracey edges.
- Do not maintain a second set of manually duplicated links for every engineering relationship. This would create two independently maintained representations of the same information.
- Treat Foam's graph as a complementary note-level view, not evidence that engineering relationships are complete.
- Exclude generated build output, caches, packages and historical fixture copies from Foam's indexed workspace to avoid duplicate notes and unrelated links. For current Foam versions, consult the workspace configuration documentation for exclusion globs.
- Leave Foam-generated link reference definitions off unless the project has a demonstrated need for them. The current Foam setting is `foam.edit.linkReferenceDefinitions` with value `off`. This avoids unnecessary source edits.
- Keep ordinary Sphinx builds read-only. Request Tracey number allocation explicitly; review any editor-driven rename or source change in Git before committing.

The same documentation can also be opened as an Obsidian vault. Distinguish shared source readability from native rendering and graph equivalence; no dedicated editor integration is required for basic co-use.

### Possible future integration

A Foam/VS Code adapter could derive navigation, completions and backlinks from the Tracey registry or exported semantic model. It could project the typed item graph without adding redundant wikilinks to authored sources or configuration for each identifier family.

This is an opportunity, not an approved implementation commitment. A shared-reference representation or an editor adapter would require explicit design, feasibility and interoperability tests; do not silently change the protected wikilink rule or infer typed relationships from arbitrary links.

The product-owner discussion of Foam-inspired features is developed further in the [traceability explorer concept and evolution decisions](../03-specification/05-interface-specifications/02-traceability-explorer.md). The implemented explorer provides interactive tabular and hierarchical exploration with backlinks and orphan findings, plus CLI-based agent access, without copying Foam's note graph visualization or adopting placeholders and transclusion.

## Evidence and limitations

Tracey's [user guide](../02-user-documentation/01-user-guide/index.md), [requirements](../03-specification/02-software-requirements.md) and [design](../03-specification/03-software-design/index.md) specify these boundaries. The [test specification](../04-verification-and-assurance/02-test-specification.md) covers structural scopes, ownership and protected contexts. The [scope integration tests](https://github.com/hermesbaby/sphinx-tracey/blob/main/tests/integration/test_scopes.py) exercise leading/trailing paragraphs, headings, lists, tables, structured elements and protection of wikilinks in real Sphinx fixtures.

See the [continuation ledger](../05-development-and-maintenance/08-evidence-ledger/index.md) for implementation and verification status. No independent cross-tool compatibility test was performed, and neither the compatibility subset nor the proposed adapter changes the release acceptance criteria.

## Further reading

- [Foam: Block anchors](https://docs.foam.md/features/block-anchors/)
- [Foam: Wikilinks](https://foambubble.github.io/foam-template/docs/features/wikilinks.html)
- [Foam: Graph visualization](https://docs.foam.md/features/graph-view/)
- [Foam: Link reference definitions](https://docs.foam.md/features/link-reference-definitions/)
- [Obsidian: Internal links](https://obsidian.md/help/links)
- [Obsidian: Backlinks](https://obsidian.md/help/plugins/backlinks)
- [Comparison with other Sphinx traceability extensions](06-solution-comparison.md)
