# WP-1 round 2: lexical families, specialized scopes and source adapters

**Status:** materially extended feasibility evidence for EXP-01, EXP-02 and EXP-09. The mechanisms have now been demonstrated on two concrete dependency stacks. No production implementation, broad supported-version range, complete semantic parity or release acceptance is claimed.

## Reproduction and compatibility

Run the six disposable probes from the repository root in an isolated Python 3.12 environment. The current stack uses the pinned requirements already in `_listings/exp09-11/requirements.txt`; the alternate stack uses `_listings/wp1-round2/legacy-requirements.txt`.

~~~bash
python -m pip install -r docs/05-feasibility/_listings/exp09-11/requirements.txt
python docs/05-feasibility/_listings/wp1-round2/run_all.py
# In a separate environment, install the alternate lock and repeat:
python -m pip install -r docs/05-feasibility/_listings/wp1-round2/legacy-requirements.txt
python docs/05-feasibility/_listings/wp1-round2/run_all.py
~~~

Both tested Linux x86_64/Python 3.12.16 stacks:

| Component | Current | Alternate |
|---|---|---|
| Sphinx | 9.1.1 | 8.2.3 |
| MyST | 5.2.0 | 4.0.1 |
| Docutils | 0.22.4 | 0.21.2 |
| markdown-it-py | 4.4.0 | 3.0.0 |
| mdit-py-plugins | 0.8.0 | 0.8.0 |
| sphinx-design | 0.8.0 | 0.6.1 |

The final six probes pass on both stacks. Retained scripts, current/alternate logs and alternate exact dependency list are under `_listings/wp1-round2/`. They use fixture-only semantic recognizers and temporary sources, not production extension code. The earlier failed alternate probe is retained as a version-specific negative result.

## Results and decisions supported

| Investigation | Evidence |
|---|---|
| Lexical boundaries/family identities | Thirteen fixture groups, 31 expected candidate occurrences and native-token parity per stack. Numbered families preserve prefix segmentation and case, normalize delimiter types for family membership only, and use integer slots without aliasing exact IDs. Test zero, singleton, dangling/repeated delimiters, slash, double caret, unknown family, Unicode-adjacent candidates, native link/code/math/strike/substitution and emphasis examples. Numeric-only rejection is still a provisional policy. |
| Pipe-table transformation map | Ten exact spans per newline variant and stack. Escaped pipe, empty middle cell, padded cell, repeated cell content and discarded excess cell match native table tokens by ordinal; extra cell is not semantic. Preserve the physical range for decoded escape characters; reject edits containing non-identical physical spelling. |
| Specialized scopes | Round-one observer lost five definitions in nested dropdown/card title, admonition title, figure caption and glossary term because native directives moved children out of temporary render containers. Track rendered child identity per parser instance; bind observations to surviving semantic nodes after rendering, rather than relying on temporary-parent attributes. Ten selected anchor scopes and ten correct innermost reference occurrences; twenty exact unique physical spans per stack, byte-identical HTML versus first observer. A repeated logical line in a bounded window is rejected, not assigned arbitrarily. |
| Embedded reStructuredText | Per-instance native Docutils Inliner observer inside MyST eval-rst; byte-identical HTML versus unmodified parser in LF and CRLF, nine exact candidate spans per variant and stack, including an included rST file, emphasized reference, heading, note and list-table cell. Native title node line points to underline; captured inliner call gives the actual title line. Escaped caret, native link, inline/fenced code and generated substitution definition do not enter the fixture registry. |
| CSV physical byte map | Five native Docutils dialect profiles (default, semicolon/custom quote, semicolon/escape, keepspace, tab), each in LF, CRLF and CR; two pending spans replaced per variant, 30 verified exact byte-preserving edits per stack. Compare decoded field text with csv.reader using actual Docutils dialect and native newline normalization. Preserve quoting, escaping, non-ASCII text, empty cells and multiline fields; synthesized caret from CSV escape is not an editable span. Malformed CSV, invalid UTF-8 and unsupported normalization rejected. |
| Real csv-table integration | Strict native HTML build of external comma CSV, external semicolon/custom quote CSV and inline CSV. Cross-check native row/cell data and six exact pending spans in physical CSV or Markdown source per stack. Tests supply directive options and physical inline-body origin explicitly; full automatic invocation discovery is not claimed. |

## Newly observed design constraints

1. **Native nodes move.** Renderer attributes on temporary inline parents are insufficient. Keep provisional observations with an invocation identity and the native output node identities; reconcile against surviving nodes before scope construction. If an observation cannot be attached unambiguously, reject it with a diagnostic. Generated contexts remain excluded. For supported Sphinx Design scopes use the native design-component identity and specific title-role ancestry, not arbitrary container classes or any rubric.
2. **Native positions can be wrong even before rendering.** In the alternate MyST stack the nested card title line map was shifted; glossary inline parsing provided a zero-origin line hint. Carry the enclosing directive invocation chain, source snapshot and its bounded physical span in addition to the logical token map. The selected fallback aligns exact logical text only within a verified enclosing invocation of the same physical file and rejects repeated matches. Production needs transformation-aware positions for ambiguous/multiline and repeated invocation cases. Do not globally search for an ID.
3. **Parser-version details differ.** markdown-it-py 3.0 uses Python str.strip for table cells; 4.4 uses mdTrim. The first alternate run failed to import mdTrim; the version-specific shim restored native split/token parity for the fixture. Two passing points are not proof that all intervening versions work. Pin the current stack as the initial development baseline, keep the alternate stack as compatibility evidence, and establish the supported range in release integration tests.
4. **rST needs a distinct observation port.** Docutils Inliner subclass initialization failed on 0.22.4 because the default customization constructs regex args from the concrete class dictionary. An instance-local observer around the supplied native Inliner.parse preserves built-in behavior without copying the complete inliner. The MyST eval-rst renderer entry point still needs a version-sensitive adapter. The initial fixture also found an existing native undefined-substitution warning when a substitution was declared and referenced inside eval-rst; the final strict fixture tests only the definition exclusion. This does not authorize changing native substitution semantics.
5. **CSV is a transformation, not a byte-string split.** Native Docutils reads line strings and reintroduces normalized newlines. Model each decoded character with a physical half-open range or an unmappable marker; distinguish literal contiguous editable spans from synthesized/widened escape spans. Cross-check the effective native dialect's decoded rows before accepting row/cell associations; compare original bytes and reparse after a proposed edit. No CSV rewrite or serializer is needed for allocation.

## Handoff contract for the next design iteration

A source adapter emits an authored observation: logical token and candidate range, native structural provenance/role, physical source snapshot identity and exact byte range when proven, inclusion and directive invocation identity, protected/generated classification. Rendering and discovery remain read-only. Registry/ownership decisions consume observations without depending on the source format. Only an authorized allocator may use a proven, contiguous byte range, after complete-corpus validation and snapshot comparison. An unresolved physical mapping never enables an edit; a missing/ambiguous semantic association must be diagnosed rather than silently manufactured.

The prototypes provide feasibility evidence for this separation. They are not replacement production parsers, and must not be copied wholesale into the package. Keep the fixtures as regression evidence while implementing the common interfaces.

## Remaining gates and sequencing

- EXP-01: Complete grammar and protected contexts, including arbitrary native roles/targets, raw HTML nesting, path/URL boundaries, malformed caret variants and all supported extensions. Confirm provisional numeric-only exclusion and exact reference punctuation policy with product owner where observable behavior is ambiguous. Registry recognition, normalized family/slot diagnostics and performance on real corpora still need production verification.
- EXP-02: Complete scope precedence and physical mappings for wrapped/indented multi-block table cells, tab expansion, nested include transforms, repeated includes and detached figure/table/code/equation anchors. Reconcile native node copies/replacements (not just moved survivors), test unknown directives and every Sphinx Design container. The selected fallback is insufficient if logical text repeats within an invocation; retain fail-closed behavior until a stronger source map is established.
- EXP-09: Complete rST grid/simple table and include variants, native role/target/footnote protection; bind CSV physical source, header options, exact effective dialect and inline cell origins automatically to directive invocations; expand encoding/BOM handling according to supported source policy. Integrate the format-normalized semantic model and multi-format allocator, verify typed edge parity and actual Tracey links. The native colon-fenced eval-rst exception remains OD-11, requiring owner approval if the requirement is changed.
- Full supported-version range and Linux/Windows matrix, actual Tracey PDF link verification and production dogfooding are not proven by these probes.

Recommend starting the independent package/test infrastructure and EXP-03/EXP-04 feasibility with the demonstrated adapter direction, while keeping the remaining WP-1 integration gates explicit. Do not freeze or close OD-01, OD-02 or OD-11 solely on these selected results.
