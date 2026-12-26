# Technical feasibility

**DR;TL:** All eight experiments were executed on 2026-12-26 as automated tests of the production code. The hypotheses hold, with the limitations below. The six older probes used a superseded syntax and are historical.

## Experiments

| ID | Hypothesis | Evidence | Result |
|---|---|---|---|
| ^EXP-01 | Carets and bare references are recognized while native MyST semantics are preserved. | TST-01, TST-02, TST-07, TST-09, TST-10 | Confirmed with an inline rule, see ADR-006 |
| ^EXP-02 | Scopes and byte positions survive wrapping, nesting, tables, directives and includes. | TST-03, TST-04, TST-05, TST-06, TST-12, TST-14, TST-27 | Confirmed, with a refusal to edit if the position is not exact |
| ^EXP-03 | Native Sphinx links distinguish case in HTML and PDF, including rows and headings. | TST-08, TST-19 | Confirmed; native labels cannot distinguish case |
| ^EXP-04 | An explicit allocator edits only pending tokens and converges. | TST-11, TST-12, TST-13, TST-21 | Confirmed, see ADR-007 |
| ^EXP-05 | Clean, incremental and parallel builds agree. | TST-20, TST-27, TST-28 | Confirmed for 16 kinds of changes |
| ^EXP-06 | A Git repository synchronizes snapshots safely. | TST-22, TST-23, TST-24, TST-25, TST-26 | Confirmed with local repositories |
| ^EXP-07 | Similarity findings are useful and do not flood technical text. | TST-18, TST-31 | Confirmed with specific rules instead of a threshold |
| ^EXP-08 | sphinx-filetree and sphinx-tracey coexist. | TST-27, TST-28, TST-29 | Confirmed; this documentation uses both |

The tests contain the exact input, expected model and expected warnings of each experiment. They are the reproducible record:

```sh
uv sync
uv run pytest -k "scopes or syntax"              # EXP-01, EXP-02
uv run pytest -k rendering                       # EXP-03
uv run pytest -k allocation                      # EXP-04
uv run pytest -k incremental                     # EXP-05
uv run pytest -k inventory                       # EXP-06
uv run pytest -k similarity                      # EXP-07
uv run python tools/benchmark.py                 # EXP-07
uv run pytest -k coexistence                     # EXP-08
```

**Environment:** Linux with Python 3.11 to 3.13, Sphinx 8.1 to 9.2, MyST-Parser 4.0 to 5.2, RapidFuzz 3.9 and 4.0, TeX Live 2023 and Git. CI repeats the tests on Linux and Windows with the [supported versions](../04-software-test-specification.md#supported-versions).

## Findings

### Parser (EXP-01)

- Markdown removes the backslash of an escaped caret before the document tree exists. The intent must be preserved in the token stream.
- In the alternative text of images, the native renderer expects text tokens. The same applies to heading anchors, which are computed from text tokens. Therefore, anchors become ordinary text tokens with additional data at the end of the Markdown phase. The native heading anchors stay the same as without Tracey.
- 92 pages of the historical archive render identically with and without Tracey (`test_native_documents_are_unchanged`). The same comparison was done once with the documentation of MyST-Parser 5.2. The documentation of sphinx-filetree, which uses the same notation by convention, causes no finding.
- Random combinations of 55 Markdown fragments cause neither errors nor edits outside of pending numbers (`test_random_documents`, 60 documents; 1,550 further documents were tried once).
- Plain numbers such as `^2` or `1.2.3` occur in ordinary text. A letter is required before the number.
- Sphinx parses each translated message as a separate document with the same parser. These fragments must only render anchors, not define them.

### Positions (EXP-02)

- MyST reports the line of some directive arguments one line too late, and that of a code block caption after the actual line. Searching the physical file and verifying the bytes solves both.
- Two identical captions with a pending number within 40 lines have no exact position. The allocator reports them and changes nothing.

### Links (EXP-03)

- LaTeX writers ignore the identifiers of table rows, list items and paragraphs. Native target nodes work in all builders.
- Numbered references need the destination to be registered in the document tree, not only in the output.

### Builds (EXP-05)

- Sphinx does not update the sidebars of unchanged pages after an incremental build. This is native behavior and also occurs without Tracey. The comparison covers the main content.

### Inventory (EXP-06)

- The experiments use local repositories, including refused logins, refused pushes and competing publications. A hosted service with real credentials was not tested.

### Similarity (EXP-07)

- The rules were calibrated with 16 typical typing errors and 30 pairs of families that are used side by side in real projects, such as HWREQ and SWREQ. All 46 pairs are classified as intended. The author of the rules selected the pairs, so this is no independent measurement of precision.
- A generated corpus with 10,000 artifacts and typical technical words, such as names of standards, encodings and units, causes no finding.

## Historical evidence migrated from sphinx-tracey-old

Source: commit df87a17f142540311e14a2d4262e921da7df20f7 of the former repository. The raw reports, runner, fixture and recorded results are retained unchanged under the historical archive at `_listings/historical/`. The full tracked source tree (124 files) of the former repository is preserved with original paths and verified Git blob hashes. Its reports and specifications are historical, not normative. The original probes use hash-based syntax, subsequently superseded by paired exclamation delimiters and now caret anchors. They ran on Linux, Python 3.12.14, Sphinx 9.1.1 and MyST 5.2.0. This establishes no production compatibility range.

| Historical probe | Evidence carried forward | Limitation / current follow-up |
|---|---|---|
| 001 MyST integration | Inline rule/custom renderer found five definitions across structure; protected controls, native links/attributes survived. Escaped hash loses intent in ordinary text. | Parser override omitted frontmatter config; old syntax. EXP-01. |
| 002 Source positions | Four LF/CRLF + UTF-8 combinations; exact nested edit ranges and three include instances mapped to original bytes. | Sliced includes and rendered-node propagation open; shadow substitution may change parsing. EXP-02. |
| 003 Native references | HTML anchors, inventory, native link, numbered figure and collision negative control passed. Explicit marker targets provided distinct actual PDF destinations and heading outline. | Inline/row IDs alone lacked LaTeX labels; case-sensitive labels and arbitrary nested heading links unverified. EXP-03. |
| 004 Live allocation | Two saves allocated 009–011 after reserved 008; reload converged; Vim autoread, no-op, changed snapshot and partial write control observed. | Isolated Linux plain Markdown allocator, no context filtering/complete corpus, final rename race and unsaved buffers unresolved. EXP-04. |
| 005 Incremental builds | Serial/two-worker incremental matched clean per-doc IDs and HTML for insert, rename, delete, include/vocabulary edit and move. | Full semantic model, scaling, selective invalidation and stale removed output pages still open. EXP-05. |
| 006 Scope resolution | Annotated ranges demonstrated nearest specialized scope, equal/overlap rejection, hierarchy and ownership; separate CRLF Markdown fixture. | Old partial/line/forward rules obsolete; caption/div/complex table synthetic; repeated include semantics open. EXP-02. |

Recorded logs reference temporary PDF/output directories; no original PDF binary or ephemeral generated output was recovered from the former Git repository. The original fixture image is preserved. Re-run only on disposable source copies using historical README instructions; the archived allocator can edit code examples and is not safe for project sources.

