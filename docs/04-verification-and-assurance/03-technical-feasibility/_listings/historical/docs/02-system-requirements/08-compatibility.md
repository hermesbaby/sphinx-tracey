# Compatibility and rendering

Support Sphinx with Python myst-parser (not the standalone mystmd engine), HTML, LaTeX and PDF. Exact supported dependency versions must be established by experiments. Preserve native explicit targets, attrs_inline/attrs_block, heading anchors, autosectionlabel, references, roles, directives and standard numbering where applicable. Native labels are not automatically promoted to Tracey objects. Register a separate internal anchor namespace (e.g. autotrace successor tracey-...) and exposed normalized standard-domain label; reject collisions with existing labels. Cross-project resolution is deferred; inventory exposure is required.

| Context | Definitions/references |
|---|---|
| Ordinary text, headings, bold, italic | Recognize |
| Lists, table cells, caption, admonition title, Markdown directive body | Recognize in supported contexts |
| Inline/literal/fenced/indented code, mathematics, comments, raw HTML/LaTeX, YAML front matter | Ignore |
| Link destinations/text, URLs, image paths/alt text | Ignore custom expressions; collect authored native links separately |
| Strikethrough, escaped opening delimiters and their associated definition-shaped spans | Ignore |
| Native target declaration | Leave unchanged |

An external marker may identify a code block without recognizing expressions inside it. References in headings are collected and validated but may suppress hyperlinks to avoid nested TOC links or invalid PDF bookmarks. Builder-dependent authored definitions/references and repeated includes are rejected; substitutions generating IDs are unsupported initially.

Definition default `[ID]`, reference default `ID`; preserve original structure and ordinary predicate text. Forward markers render at canonical position. Missing reference displays ID without valid link; pending marker visible. Styles customizable through HTML CSS classes and documented LaTeX styling. Rendered scope outlines are not default behavior.

All semantic models must be builder-independent. PDF tests shall verify actual link destinations. Native numref support preserved where target type allows it; arbitrary inline scope does not promise numbering.
