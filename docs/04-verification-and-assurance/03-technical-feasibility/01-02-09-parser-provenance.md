# `WP-1`: parser observation and physical source provenance

**Status:** partial evidence for EXP-01, EXP-02 and EXP-09; OD-01, OD-02 and OD-11 remain open. No production code, supported-version range, complete semantic model or acceptance-test pass is claimed.

## Hypothesis and experiment

A per-parser observation layer can capture candidate positions in the original inline input while allowing the native parser to consume precisely the same tokens. Native structural ancestry can associate observations with selected whole scopes; a separate physical source map is needed for exact byte ranges. This revisits the archived hash-based experiments with the current caret syntax, including the definition lists now used in the binder.

Tested on Linux x86_64, Python 3.12.16; Sphinx 9.1.1, MyST 5.2.0, markdown-it-py 4.4.0, Docutils 0.22.4 and sphinx-design 0.8.0. Use the existing pinned dependencies under `_listings/exp09-11/requirements.txt`. From the repository root in an isolated environment:

~~~bash
python -m pip install -r docs/04-verification-and-assurance/03-technical-feasibility/_listings/exp09-11/requirements.txt
python docs/04-verification-and-assurance/03-technical-feasibility/_listings/wp1/run.py
# With the pinned TinyTeX bin directory first on PATH:
python docs/04-verification-and-assurance/03-technical-feasibility/_listings/exp09-11/exp09.py
~~~

Both runners use disposable temporary directories. The observer never modifies the source; the pending-ID edit test constructs a new byte string. Raw results are in `_listings/wp1/run.log` and `_listings/wp1/exp09-tinytex.log`. Probe code is not an installable extension.

## Results

| Check                               | Observed result                                                                                                                                                                                                                                                                                                                                                      |
| :---------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Parser hook and native token parity | Same native token types, text, nesting, attributes and line maps with and without observation; only side metadata differs. Custom MyST parser registration via Sphinx's add_source_parser; preserves native file-level configuration.                                                                                                                                |
| Native HTML                         | Four strict native/observed build pairs, LF/CRLF and ASCII/UTF-8; each pair produces byte-identical index HTML. The known native strikethrough warning is explicitly suppressed in both configurations.                                                                                                                                                              |
| Lexical fixture                     | Six eligible lexical definition candidates, nine bare reference candidates, four malformed candidates in top-level Markdown tokens; protected code, escapes, native links/images, sample wiki expressions, HTML/comments, math and generated substitution excluded in tested fixture. Numeric-only caret candidate classified as malformed under provisional policy. |
| Native structural association       | Nine selected anchor scopes: ATX and Setext sections, paragraph, list item introduction, definition-list term, pipe row, list-table row, note paragraph and sliced include paragraph. Twelve references attributed to the appropriate innermost identified scope.                                                                                                    |
| Physical spans                      | 25 observation spans in each of four variants (nine definitions, twelve references, four malformed candidates), 100 total; all nonoverlapping for this fixture. Full logical-line alignment and native table-cell ordinal distinguish repeated text and UTF-8 byte positions. Slice includes resolve to physical included file and original line.                    |
| Naive source search                 | Six missing or ambiguous positions per variant: repeated bare IDs, repeated table cells, a zero-width definition-term map, and a malformed token sharing a prefix of another. Unique string matching alone is not safe for write-back.                                                                                                                               |
| Negative placement controls         | Embedded anchor, detached paragraph marker, header and middle-cell anchor rejected; first/last body-row anchors accepted; two anchors in one paragraph or row reject the duplicated scope. Ten candidates checked independently.                                                                                                                                     |
| Pending span                        | Replacement of one pending marker preserves every other byte including CRLF/UTF-8 and YAML text. No physical source changed. This does not test a corpus-wide allocator.                                                                                                                                                                                             |
| EXP-09 native PDF rerun             | The existing seven-table experiment passes strict native HTML and native LaTeX generation, and actual TinyTeX pdflatex/latexmk compilation succeeds (113523 bytes in this run). Existing CSV comma/quote/CRLF exact edit and malformed CSV rejection repeat successfully. No Tracey-created links or semantic PDF parity tested.                                     |

The initial observational integration also discovered a false positive: a MyST substitution expanded to a caret definition and entered a nested inline parse. A renderer guard around substitution expansion removes it from observations while preserving native HTML. The initial raw candidate search also could not map repeated text and a definition-list term. The retained runner checks the corrected behavior, not an assumption that all syntaxes share reliable line maps.

## Design direction

Prefer a per-instance parser adapter that observes the original inline parsing decisions without consuming or rewriting the syntax during discovery. Prototype uses an explicit MyST parser subclass, a scoped markdown-it core inline-rule replacement and observation wrappers around ordinary text/emphasis/fallback. Observations follow the native renderer into semantic nodes, including paragraphs moved into list-table rows. Do not patch module globals, run a regex over rendered text, or derive editable spans solely from doctree source and line values.

Keep three distinct stages:

1. Native parse observation: emit lexical candidate and protected/generated context evidence with logical token identity, inline offsets and source/instance identity.
2. Physical mapping: obtain exact source ranges from source snapshots, transformation maps, and format-specific substructure (for example row/cell ordinal and include slice). Verify original bytes. An ambiguous/missing map is a diagnostic and must not become an authorized edit.
3. Structural and registry interpretation: associate candidates with eligible whole scopes, validate boundaries and containment, build registry, then classify references and assign each its innermost owner. Builder projection is separate.

The narrow observer retains native token and HTML output for the tested fixture, but reproduces part of the MyST parser entry point and relies on markdown-it rule ordering and renderer internals. Treat these as version-sensitive dependencies behind the adapter, not yet a stable public extension contract. Establish explicit version guards, integration parity tests and compatibility ranges before freezing.

## Remaining feasibility gates

- EXP-01: no complete maximal-token grammar, family inference, reference classification, punctuation/Unicode boundary, native roles/targets/footnotes, arbitrary nested links, raw HTML, path, substitution or syntax-extension coverage. The probe has a fixed fixture registry and limited lexical masks; it does not implement full controlled grammar. Measure precision including numeric-only policy and unsupported syntax. Confirm parser integration across supported versions, including parser coexistence.
- EXP-02: complete specialized scope precedence (figure captions, detached trailing anchors, blockquotes, nested cards/glossaries, multi-paragraph table cells, unknown wrappers, identified nested scopes) and exact boundaries. General source mapping still needs transformation maps for escaped pipes, indentation/tab expansion, multiline slicing and nontrivial native rewrites. The selected aligner is a guarded fixture prototype; its simple pipe-row splitting is not a production mapping algorithm. Repeated includes/duplicate instances still need evidence. Validate actual diagnostics and source columns.
- EXP-09: native table shapes and TinyTeX compilation are established, not full Tracey semantic parity. Embedded rST bypasses the tested Markdown inline observer; use a distinct native rST adapter that captures authored input before destructive normalization. CSV requires a dialect-aware physical field map and correct association to native row/cell semantics; prior scanner handles only one dialect. Verify inline/external CSV resource provenance, rST includes, multi-format allocator and actual output/links. The existing negative colon-fenced eval-rst result is reproduced; OD-11 remains open pending product-owner decision. No Excel support.
- Actual Tracey link rendering, native label interoperability, PDF destinations and bookmarks are EXP-03, not inferred from successful native PDF compilation.

Do not close the open decisions or freeze the detailed adapter interfaces on the strength of these selected fixtures alone. Continue with the remaining `WP-1` gates, then carry forward the observed native-scope and physical-source separation into `WP-2`.

## Round-2 follow-up

See [lexical families, specialized scopes and source adapters](01-02-09-adapter-followup.md) for updated evidence, including the temporary-parent observation defect and its selected resolution, source mapping for transformed tables and embedded rST, CSV dialect tests and the alternate dependency stack. This first-round record is retained unchanged as historical evidence except for this link.
