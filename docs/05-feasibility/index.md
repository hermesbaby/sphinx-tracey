# Technical feasibility

**DR;TL:** The historical six probes established useful mechanisms on one limited configuration. The new caret grammar, structural scope, case-sensitive identity, Git inventory, similarity diagnostics, directive compatibility and heterogeneous source adapters are not verified. These experiments gate production design commitments.

## Current experiment plan

| ID | Hypothesis and experiment | Acceptance / evidence |
|---|---|---|
| ^EXP-01 | Source-aware caret recognition and bare references preserve native MyST semantics. Include all supported grammar, escapes, malformed tokens, punctuation, frontmatter, extensions and protected contexts; compare token/doctree output before/after. | TST-01, TST-02, TST-07, TST-09, TST-10; documented hook and supported version range, exact diagnostics. Decide numeric-only lexical safeguard. |
| ^EXP-02 | Structural association and byte provenance survive wrapping, nested lists, rows, captions, directives, Setext, detached anchors and includes. | TST-03, TST-04, TST-05, TST-06, TST-12, TST-14, TST-27; exact whole scopes, no forward association, UTF-8/LF/CRLF ranges. |
| ^EXP-03 | Native Sphinx can render case-distinct identities and actual HTML/PDF links, including rows and headings, without native collision or broken bookmarks. | TST-08, TST-19; actual PDF links/outline, HTML IDs and inventory. |
| ^EXP-04 | A shared explicit allocator and pre-build workflow safely edit only pending zero-suffix tokens and converge. | TST-11, TST-12, TST-13, TST-21; clean no-op, byte-level assertions, snapshot conflict and partial failure. |
| ^EXP-05 | Global registry and outputs converge in clean, incremental and parallel Sphinx builds. | TST-20, TST-27, TST-28; compare model/diagnostics and affected actual HTML/PDF, external snapshot changes. |
| ^EXP-06 | Directory snapshots in a Git inventory can synchronize automatically, tolerate offline cache, preserve branch selection and survive concurrent publication. | TST-22, TST-23, TST-24, TST-25, TST-26; disposable remotes and concurrency fixtures, no force push, provenance and cache. |
| ^EXP-07 | RapidFuzz can provide useful exact-case/typo diagnostics without flooding realistic technical content. | TST-18, TST-31; measure precision/recall, suggestion bounds and deterministic order, select threshold empirically. |
| ^EXP-08 | sphinx-filetree and sphinx-tracey coexist, virtual navigation introduces no semantic artifacts, both can dogfood with strict HTML and actual article-style LaTeX/PDF (howto) using TinyTeX. | TST-27, TST-28, TST-29; real fixture, complete HTML and article-style PDF artifacts, TinyTeX release and package/tool provenance, supported versions/platforms. |
| ^EXP-09 | Format-independent adapter contract supports explicit directive/fence compatibility, embedded reStructuredText and local CSV with full semantic equivalence and exact safe pending-token allocation. | TST-05, TST-06, TST-17, TST-32, TST-33; native doctree/real HTML/PDF parity, supported versions incl. sphinx-design, original-byte spans, quoting/dialect round-trip and spreadsheet/remote exclusions. |
| ^EXP-10 | Read-only diagram adapters extract visible authored bare references from embedded/external PlantUML and Mermaid, SVG, compressed/uncompressed Draw.io and embedded Draw.io SVG model without arbitrary code execution or rendering/markup false positives. | TST-34, TST-35, TST-36, TST-37; exact references/locations, caret negative controls, hashes before/after allocator and builds, model-vs-render deduplication, safe XML/decompression limits, no typed edges/definitions or writes. |
| ^EXP-11 | Transitive effective-resource discovery and placement ownership are builder-independent and stable in incremental/parallel builds, including reuse of read-only diagrams, external CSV, removals and changed source without changed document. | TST-28, TST-33, TST-36, TST-37; clean-equivalent model and real HTML/PDF navigation to authored figure destinations, native dependency tracking, path safety and cycle controls; no element-level image hyperlinks required. |
| ^EXP-12 | Native sphinxcontrib.datatemplates output can be observed as read-only semantic input, distinguishing its invocation and rendered structures from protected/generated output and tracking data/template dependencies. | TST-38; real native builds, rendered definitions/references/typed edges and exact HTML/PDF targets, no write-back, dependency changes and deterministic clean/incremental/parallel equivalence on supported versions. |

EXP-01, EXP-02 and EXP-09 have partial WP-1 experimental evidence: see [parser observation and physical source provenance](01-02-09-parser-provenance.md) and [round-2 lexical, scope and adapter follow-up](01-02-09-adapter-followup.md). EXP-09, EXP-10 and EXP-11 also have the earlier [source-adapter and resource probes](09-11-source-adapters.md). These experiments remain open until all acceptance gates pass. EXP-03 and EXP-04 now have partial [WP-2 mechanism evidence](03-04-link-allocation.md); neither is closed. Other current experiments are planned, not executed. Record hypothesis, exact versions/platform, inputs, commands, assertions, logs and output artifacts; retain failed controls and limitations. Isolate historical code from production.

~~~{toctree}
:hidden:

01-02-09-parser-provenance
01-02-09-adapter-followup
03-04-link-allocation
09-11-source-adapters
~~~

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

