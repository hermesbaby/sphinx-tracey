# User guide

**DR;TL:** Put `^REQ-001` at the beginning or end of a heading, paragraph, list item or table row to define an artifact. Write `REQ-001` anywhere else to refer to it. Everything else is optional.

Audience: Authors and maintainers of Sphinx documentation in Markdown. All identifiers in the examples are fictitious.

## 1. Set up

Install the package and enable it in `conf.py`. It activates MyST-Parser by itself.

```python
extensions = ["sphinx_tracey"]
```

Until the first release, install it from the repository:

```sh
pip install git+https://github.com/basejumpa/sphinx-tracey
```

No other setting is necessary. You need not declare types, prefixes or number formats.

## 2. Define artifacts

A definition is a caret directly followed by the identifier. It must stand at the beginning or the end of a structural element. Both positions mean the same.

```markdown
## Authentication ^REQ-001

The system shall authenticate the operator.

^REQ-002 The system shall log
failed attempts.

The log shall be readable by auditors. ^REQ-003
```

### 2.1 What belongs to an artifact

The anchor identifies the complete element, never a line or a sentence.

| Position of the anchor | Artifact |
|---|---|
| Title of the document | The whole document |
| Heading | The section with all its subsections |
| Paragraph | The whole paragraph |
| First paragraph of a list item | The item with everything inside |
| Start of the first or end of the last cell of a row | The row |
| Caption of a figure, table or listing, title of an admonition | The whole element |
| First paragraph of a quotation or a footnote | The whole quotation or footnote |
| Term of a definition list | The term with its definitions |
| Separate line after a list, table, figure, quotation, admonition, code block, formula or container | The preceding element |

```markdown
- ^SC-001 Camera subsystem
  - ^SC-002 Camera controller
  - ^SC-003 Image acquisition

| ID       | Requirement    |
|----------|----------------|
| ^REQ-004 | Authentication |
| ^REQ-005 | Authorization  |

^TAB-001
```

`TAB-001` is the whole table. Keep the blank line before a separate anchor, otherwise Markdown makes it a part of the element.

Artifacts can be nested. A reference belongs to the innermost artifact that contains it. Nesting itself is no relationship.

### 2.2 Identifiers

- Letters `A-Z`, `a-z` and digits, in segments separated by a single `-`, `_`, `.` or `:`.
- At least one letter must precede the number. Plain numbers are never identifiers.
- Case matters: `REQ-001` and `req-001` are different.
- `REQ-001`, `REQ_001` and `REQ:1` are different names of the same number in the family `REQ`. Only one of them can exist.
- Identifiers without a number, such as `^LOGIN`, are allowed. Prefer distinctive names, because every occurrence of the word becomes a reference.

### 2.3 Text that looks like an identifier

Code, formulas, link texts, URLs, paths, comments, raw HTML, strikethrough text, footnote labels and wikilinks are never interpreted. Escape the caret or a delimiter to write an identifier literally:

```markdown
\^REQ-001 is no definition and REQ\-001 is no reference.
```

An exponent such as `x^2` is ordinary text.

## 3. Refer to artifacts

Write the identifier. The output shows a link with the title as a tooltip.

```markdown
The rationale is described in ADR-004. See REQ-001, REQ-002 and REQ-003/REQ-004.
```

Tracey recognizes an identifier if it is defined, or if its family has at least one member. `REQ-999` is reported as undefined, whereas `UTF-8` stays ordinary text.

Native references work as well, for example `` {ref}`REQ-001` `` or `` {numref}`FIG-001` ``. Native labels ignore case, so they are not available for identifiers that differ only by case.

## 4. State relationships

An ordinary mention creates a generic reference from the surrounding artifact. A stronger claim needs a complete line in a controlled form:

```markdown
## Authentication test ^TC-001

Verifies REQ-001 and REQ-002.
REQ-003 is verified by TC-001.
See also ADR-001.
```

Without an explicit subject, the innermost artifact is the subject. Anything beyond this form is prose and creates generic references only: `Partly verifies REQ-001` makes no claim.

| Type | Forward | Inverse |
|---|---|---|
| `see` | see, see also; siehe, siehe auch | |
| `satisfies` | satisfies; erfüllt | (is) satisfied by; wird erfüllt durch, wird erfüllt von, (ist) erfüllt durch |
| `verifies` | verifies; verifiziert, prüft | (is) verified by; (wird) verifiziert durch, (wird) geprüft durch |
| `implements` | implements; implementiert | (is) implemented by; (wird) implementiert durch |
| `depends-on` | depends on; hängt ab von | (is) required by; wird benötigt durch, (wird) benötigt von |
| `supersedes` | supersedes; ersetzt | (is) superseded by; (wird) ersetzt durch |

Separate several targets with commas, `&`, `+`, `and` or `und`.

### 4.1 Tables

A phrase as column header applies to all cells below it:

```markdown
| ID      | Description | Verifies         | Depends on |
|---------|-------------|------------------|------------|
| ^TC-001 | Login       | REQ-001, REQ-002 |            |
| ^TC-002 | Logout      | REQ-003          | TC-001     |
```

Such a cell must contain only identifiers. Leave it empty or write a dash if there is no relationship. In other columns, a cell can contain a complete declaration, such as `is verified by TC-003`.

### 4.2 Your own vocabulary

```python
tracey_relationships = {
    "mitigates": {
        "forward": ["mitigates", "reduces"],
        "inverse": ["is mitigated by"],
        "neutral": ["mitigation"],
        "families": [("DD", "RSK")],
    },
    "verifies": {"forward": ["checks"]},  # adds a phrase to a built-in type
}
tracey_conjunctions = ["as well as"]
```

`families` restricts a type to pairs of source and target. A neutral phrase has no direction of its own, so it needs `families` to determine one.

## 5. Number automatically

Write a number that consists of zeros and let the command replace it:

```markdown
^REQ-000 New requirement
```

```sh
sphinx-tracey allocate docs --dry-run   # only show the new numbers
sphinx-tracey allocate docs
```

- The new number follows the highest one of the family, including unresolved references, so that a number is never reused by accident.
- The width follows the existing members. `^REQ-0000` requests at least four digits.
- You can write as many requests as you like, also identical ones, in one or several documents. Each one gets its own number, in the order of file names and positions.
- Only the token changes. Existing identifiers are never renumbered.
- Nothing is written if the documentation contains malformed or contradictory definitions.
- Ordinary builds never change your sources. They warn about pending numbers.
- The command returns 0 on success, 1 if it refused or failed to write, and 2 for invalid arguments or settings.

For live editing, combine it with [sphinx-autobuild](https://github.com/sphinx-doc/sphinx-autobuild). The cache directory accelerates the repeated calls:

```sh
sphinx-autobuild --pre-build "sphinx-tracey allocate docs -d .tracey-cache" docs _build/html
```

Save your editor's buffer before the command runs, and let the editor reload the file afterwards. If two branches allocate the same number, the first build after the merge reports the duplicate. Decide yourself which artifact gets a new number.

To retire an artifact, move its definition to a chapter for retired items. Its number stays reserved.

## 6. Generate views

| Directive | Content |
|---|---|
| `trace-index` | Table of artifacts |
| `trace-list` | List of artifacts |
| `trace-matrix` | Direct relationships between two groups of families |
| `trace-next-id` | Next free number of each family |

````markdown
```{trace-index}
:family: REQ
:columns: id, title, incoming
:type: verifies
```

```{trace-matrix}
:rows: TC
:columns: REQ
:type: verifies
```
````

| Option | Meaning |
|---|---|
| `family` | Families, separated by commas |
| `id`, `document` | Patterns such as `REQ-1*` or `tests/*` |
| `scope` | Kinds of elements, such as `section` or `row` |
| `within`, `exclude-within` | Only artifacts inside, or not inside, of another artifact |
| `sort` | `id` (default) or `document` |
| `external` | Include artifacts of other projects |
| `type` | Relationship types of `trace-index` and `trace-matrix`; `references` are generic ones |
| `columns` | For `trace-index`: `id`, `title`, `document`, `family`, `scope`, `outgoing`, `incoming`. For `trace-matrix`: families |
| `rows` | Families in the rows of `trace-matrix` (required) |
| `direction` | `outgoing` (default) marks relationships from row to column, `incoming` those from column to row |

The filters of a matrix apply to its rows. Views only show declared relationships. They do not prove that a test was executed or passed.

`sphinx-build -b tracey docs _build/tracey` writes the complete model to `tracey.json`. The field `valid` is false if errors affected it.

## 7. Check coverage

Constraints turn missing relationships into warnings:

```python
tracey_constraints = [
    {"family": "REQ", "type": "verifies"},  # at least one incoming relationship
    {"family": "TC", "type": "verifies", "direction": "outgoing", "min": 1, "max": 5,
     "severity": "error"},
]
```

## 8. Connect projects

Projects exchange their artifacts through a common Git repository. Create an empty repository and enter its URL in each project:

```python
project = "camera-software"  # unique among all projects
tracey_inventory_url = "https://github.com/example/tracey-inventory.git"
html_baseurl = "https://docs.example.org/camera-software/"
```

`html_baseurl` is the address of the published documentation, which is the destination of links from other projects.

**Reading:** Each build fetches the inventory. For every other project, it uses the snapshot of the branch with the same name as yours, or the snapshot of the default branch if there is none. Without a connection it uses the last fetched state and warns.

**Publishing:** A successful `html` or `dirhtml` build publishes the artifacts of your project if all of these conditions are met:

- The sources are committed. Uncommitted changes stay local.
- The definitions are valid, and there are no pending numbers. A strict build (`-W`) has no warnings at all.
- The build belongs to a branch. Pull requests, tags and detached checkouts only read.
- The published snapshot is not newer than your commit.

The build log states why a snapshot was not published. It contains identifiers, kinds of elements, titles of headings and captions, and destinations, but no other text.

Identifiers must be unique in all connected projects. Use a prefix for each project.

Git handles the login. Automated builds need a credential helper or an SSH key with write access to the inventory, and the complete history of the sources (`fetch-depth: 0` in GitHub Actions). The cache is in the user's cache directory; `SPHINX_TRACEY_CACHE` changes its location.

## 9. Settings

| Setting | Default | Meaning |
|---|---|---|
| `tracey_relationships` | `{}` | Additional relationship types and phrases |
| `tracey_conjunctions` | `[]` | Additional words between targets |
| `tracey_constraints` | `[]` | Limits for the number of relationships |
| `tracey_id_format` | `"[{id}]"` | Appearance of an identifier at its definition |
| `tracey_inventory_url` | `""` | Git repository that connects projects |

The style sheet uses the classes `tracey-id`, `tracey-ref`, `tracey-pending`, `tracey-invalid`, `tracey-undefined` and `tracey-view`.

## 10. Diagnostics

All findings are native Sphinx warnings with file, line and column. `sphinx-build -W` fails on each of them. `suppress_warnings = ["tracey.similar_family"]` hides a kind.

| Code (`tracey.`) | What to do |
|---|---|
| `malformed_definition` | Correct the identifier as described in the message |
| `misplaced_anchor` | Move the anchor to the beginning or end of its element |
| `stray_identifier` | Attach the separate anchor to a paragraph, or remove it |
| `ambiguous_scope` | Insert a blank line, or remove what separates the anchor from its element |
| `multiple_definitions` | Keep one anchor per element |
| `unsupported_context` | Do not generate definitions by substitutions or conditional content |
| `duplicate_id`, `duplicate_number` | Give one of the artifacts another number |
| `repeated_definition` | Include the file only once, or exclude it from the documents |
| `anchor_collision` | Rename the native label or the artifact |
| `undefined_reference` | Correct the reference or define the artifact |
| `potential_typo`, `similar_definition`, `similar_family` | Check the spelling. Nothing is corrected automatically |
| `pending_allocation` | Run `sphinx-tracey allocate` |
| `allocation_conflict`, `allocation_write_failed` | Read the message and repeat the command |
| `relationship_conflict` | The cell contradicts its header, or the families are not allowed |
| `missing_subject` | Name the subject, or move the declaration into an artifact |
| `ambiguous_predicate` | Use a directed phrase, or configure `families` |
| `invalid_relationship_cell` | Write only identifiers, separated by commas |
| `constraint_violation` | Add the missing relationship |
| `inventory_unavailable`, `inventory_stale`, `inventory_authentication` | Check the connection to the inventory |
| `inventory_conflict` | Resolve the duplicate, or publish from the newest commit |
| `missing_destination` | Set `html_baseurl` in the other project |
| `invalid_configuration` | Correct the setting; its default is used instead |

## 11. Limitations

- Only Markdown documents are interpreted. reStructuredText, docstrings and `eval-rst` blocks remain native.
- Extensions with a Markdown parser of their own, such as MyST-NB, are not supported and reported.
- A declaration must fit in one source line.
- LaTeX output shows references in headings and captions as text, because links would damage the bookmarks.
- In translated output, a translator must keep the identifiers and carets of the message. The relationships always come from the authored language.
