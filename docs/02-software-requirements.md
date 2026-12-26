# Software requirements

**DR;TL:** Tracey shall derive a deterministic, case-sensitive engineering artifact and relationship model from authored Markdown, support safe automatic allocation and distributed traceability, and expose actionable diagnostics and native Sphinx outputs.

Status: normative and implemented, 2026-12-26. The tables and grammar below are normative; examples are independent fixtures rather than project artifacts. The [test specification](04-software-test-specification.md) shows the verification of each requirement. Rules marked *refined* were added or made precise during implementation.

## Requirements

| ID | Requirement |
|---|---|
| ^REQ-001 | Recognize a definition only as a single unescaped caret immediately followed by a valid identifier, at an eligible leading or trailing structural boundary. Bare complete identifiers are references. No legacy or configurable syntax. |
| ^REQ-002 | Apply the lexical grammar and protected-context rules below; consume malformed definition candidates once, warn with location and correction guidance, and create no artifact, reference or allocation from their spans. |
| ^REQ-003 | Determine the entire artifact scope using the structural scope table; leading and trailing placements yield equivalent identity and scope. No physical-line or partial-paragraph scopes, no forward attachment, no sentence parsing. |
| ^REQ-004 | Permit one defining anchor per structural element; reject identical or partially overlapping identified scopes. Arbitrarily nested disjoint/contained scopes are valid. |
| ^REQ-005 | Require case-sensitive exact identifier uniqueness within the effective inventory; preserve authored spelling and location-independent identity. Never normalize spelling for semantic resolution. |
| ^REQ-006 | Derive numbered and singleton families automatically, without author-specified patterns; use delimiter-independent, case-sensitive family keys, preserving internal segment boundaries and distinguishing singleton from numbered families. |
| ^REQ-007 | Discover definitions, pending requests and selected external inventory before classifying references; recognize all known exact IDs and known-family candidates independent of document processing order. Unknown unrelated text remains ordinary prose. |
| ^REQ-008 | Allocate only a definition whose entire trailing decimal suffix has value zero; a non-numbered definition remains a valid singleton. Reject trailing separators. |
| ^REQ-009 | Enforce unique integer slots within an effective numbered family, even when two spellings or zero padding differ; reserve slots of recognized unresolved references. |
| ^REQ-010 | Allocate the highest occupied slot plus one by default, starting at one; a first-free policy may be offered as a non-mandatory option only if explicitly specified. Compute width as the maximum of existing completed family member width, request width, and required digits; preserve authored delimiters and capitalization. |
| ^REQ-011 | Allocate batches deterministically by normalized project-relative physical path and source offset, reserve planned assignments, update only pending token spans, preserve all other bytes/encoding/line endings, and never automatically rename or renumber completed IDs. |
| ^REQ-012 | Support an explicit allocation CLI, dry-run, and live-save pre-build workflow using the same recognition/allocator contract; ordinary preview, CI and release builds shall not edit authored sources. Pending requests in ordinary builds warn and are not reference targets. |
| ^REQ-013 | Validate the complete effective source corpus, including eligible unchanged sources and supported includes, before allocation. Reject invalid or conflicting plans before writes; lock cooperating writers, compare source snapshots, atomically replace individual files, stop/report partial writes, preserve unchanged file mtimes, and converge without rebuild loops. |
| ^REQ-014 | Identify all authored bare reference occurrences and resolve exactly against the selected local/external registry. Unresolved recognized references warn; preserve occurrences, and emit generic directed edges only for resolved references with a structural owner. |
| ^REQ-015 | Attribute each reference to the innermost identified scope; do not inherit references into enclosing artifacts. Expose structural containment as metadata only, never as semantic links. An explicit typed subject does not alter structural ownership. |
| ^REQ-016 | Recognize typed relationships exclusively from complete controlled declarations and typed table columns as specified below. Support explicit/implicit subjects, active/passive direction, compatible neutral vocabulary and multiple full target identifiers. |
| ^REQ-017 | Resolve and validate both endpoints of typed edges; deduplicate canonical source/type/target edges but preserve each authored occurrence, matched vocabulary, source provenance and direction. Compute transitive reachability only on request. |
| ^REQ-018 | Support multiple typed table columns, explicit cell declarations, neutral headers, mixed styles, redundant compatible predicates, and empty cells. Diagnose conflicting header/cell predicates, invalid nonempty typed cells or missing implicit subjects. |
| ^REQ-019 | Supply reusable English and German vocabulary including see/see also and their German equivalents. Support optional additive vocabulary, allowed family pairs and conjunction rules independent of output language. Do not infer negation, conditional assertions or semantic type solely from spelling/containment. |
| ^REQ-020 | Emit deterministic, actionable diagnostics for similar completed definitions, similar families and unresolved references with sufficiently similar candidates. Suppress ordinary numeric variations within a family from definition similarity. Use a similarity library; never fuzzy-resolve, auto-correct, allocate, or create semantic occurrences for unknown-family typo candidates. |
| ^REQ-021 | Use stable diagnostic codes, source path/line/column and related locations where available. Invalid semantic data shall be excluded; preserve useful preview when safe; strict Sphinx warning mode shall fail as native Sphinx does. |
| ^REQ-022 | Render definition IDs visibly, preserving authored leading/trailing placement, with default format [ID]; render references visibly as ID and link to proper destinations where supported. Formatting affects presentation only. |
| ^REQ-023 | Preserve native Sphinx/MyST processing, labels, heading/figure/table numbering, links, roles, directives, protected contexts and builder semantics. Register compatible native labels and separate safe internal destinations; reject collisions. Only bare Tracey reference syntax creates custom authored trace occurrences. |
| ^REQ-024 | Support builder-independent semantics in HTML and LaTeX/PDF including actual link destinations. Suppress unsafe nested links/bookmark markup as needed. Native links are not rewritten; wikilink/embedded expressions are protected, not interpreted as Tracey relationships. |
| ^REQ-025 | Expose a project-wide machine-readable deterministic versioned JSON model of definitions, scopes, occurrences, direct edges, structural metadata, diagnostics and provenance. Generated links shall never become authored occurrences. |
| ^REQ-026 | Provide next-ID, index, list and trace matrix views; support sensible filtering/sorting, incoming/outgoing direct coverage and empty results. Next-ID includes inferred numbered families, excluding singletons; no mandatory configured family catalog. |
| ^REQ-027 | Support optional explicit relationship-count constraints over selected families, direction and relationship type; never treat a generic mention or declared verification as successful execution. Unreferenced objects, self-references and semantic cycles are allowed. |
| ^REQ-028 | Treat retired identities as ordinary definitions when retained in retirement documentation; no special retirement database or central reservation service. |
| ^REQ-029 | Support an optional Git inventory URL as the only mandatory inventory-specific setting when enabled; no type, protocol, project, branch or manual synchronization setting. Derive project identity from standard Sphinx project metadata; derive branch/default branch from Git context. |
| ^REQ-030 | Store each contributing project/branch snapshot in directories within the inventory repository, not one inventory Git branch per source branch. Select a matching branch snapshot per external project, or its default-branch snapshot if the matching snapshot is absent. Never fall back for individual missing IDs. |
| ^REQ-031 | Use the selected external snapshots and current local state as the effective registry; do not let an older self-snapshot compete with current local definitions. Reject globally ambiguous exact identities across projects; no implicit local precedence or project-qualified reference dialect. |
| ^REQ-032 | Synchronize automatically when an inventory URL is configured; on remote failure, warn and use the last valid cached snapshot if available; otherwise continue local processing with diagnostic. Authentication failures, stale/unavailable data and unresolved external IDs shall not be silently treated as success. |
| ^REQ-033 | Publish only a successfully validated snapshot corresponding to a committed source revision; dirty working-tree previews and uncommitted allocations remain local. Record project, branch, default branch, source commit, version/schema and available destinations; publication must not require rewriting authored sources. |
| ^REQ-034 | Preserve unrelated project/branch snapshots and the last valid publication. Detect conflicting concurrent updates, refuse stale overwrites, do not force-push, and report conflicts. Do not claim collision-free cross-branch allocation; diagnose conflicts when observed and require explicit author resolution. |
| ^REQ-035 | Resolve external references semantically when an exact target is available; use a verified publication destination when provided; diagnose absent/unavailable destination rather than invent a URL. Inventory absence must not break local artifact processing. |
| ^REQ-036 | Reject repeated instantiated definitions or unsupported conditional/builder-dependent authored semantics. Preserve source/instance provenance for includes and diagnostics. Generated substitutions producing IDs are unsupported initially. |
| ^REQ-037 | Produce equivalent models, diagnostics, and affected outputs for clean, incremental and parallel builds, including add/delete/move/rename, configuration changes and external snapshot changes. |
| ^REQ-038 | Keep runtime independent of uv and PDF toolchain. Initial acceptance targets Linux and Windows; supported Python/Sphinx/MyST versions shall be explicitly established and verified. |
| ^REQ-039 | Use committed dependency resolution, automated tests, immutable tag-derived versions and release-gated tested distributions as specified in the design. Publish only validated release tags reachable from main. |
| ^REQ-040 | Build the project's own documentation with sphinx-filetree and sphinx-tracey once supported; when sphinx-filetree is unavailable on PyPI, obtain it directly from its Git repository as a pinned documentation/development dependency. Strict HTML and actual PDF builds with both extensions and the release candidate are mandatory release gates alongside independent tests. |
| ^REQ-041 | Keep source and inventory operations reproducible, non-destructive and independent of output builder. No AI/NLP inference, proprietary database, central reservation service, lifecycle/approval system or certification claim. |
| ^REQ-042 | Ensure similarity diagnostics and allocation plans are deterministic and practical for realistic corpora; benchmark and document performance and false-positive behavior before release. |

## Syntax and boundaries

~~~ebnf
definition = "^", identifier ;
reference = identifier ;
identifier = segment, { delimiter, segment } ;
segment = alphanumeric, { alphanumeric } ;
delimiter = "-" | "_" | "." | ":" ;
alphanumeric = ASCII letter | ASCII decimal digit ;
~~~

A definition has no internal whitespace, repeated separator, trailing separator or slash. Do not accept a prefix of a longer malformed candidate as a valid identifier. Carets inside native syntax are protected. A leading/trailing anchor lies at a logical content boundary (after structural Markdown markers), not merely at the start/end of an arbitrary wrapped line. Whitespace outside the token is permitted. A detached leading marker warns. For a table row the first cell must start with the anchor or the last cell end with it; one-column tables permit either. Header cells are not row artifacts. Explicit captions/title associations take precedence.

The maximal nonempty decimal suffix determines a numbered identity; zero is reserved for pending allocations. Separator type before the suffix is immaterial, and the other separators separate family segments irrespective of kind. Case and segment boundaries remain significant. A contiguous prefix without internal delimiter is one segment. A non-numbered identity is a singleton with a distinct family kind. A numbered identifier must have a nonempty prefix containing at least one ASCII letter, to avoid reserving ordinary numbers (confirmed by EXP-01), and at most 18 digits in its number (*refined*). Family membership does not normalize the exact identifier used for linking.

| Literal candidate | Interpretation |
|---|---|
| `^REQ-001, ^REQ_001, ^REQ.001, ^REQ:001, ^REQ001` | Same numbered family and integer slot; distinct spellings, not aliases |
| `^REQ-CAMERA-001, ^REQ_CAMERA.002` | Same family of segments REQ and CAMERA |
| `^REQCAMERA-003` | Distinct family, one segment |
| `^req-001` | Different case-sensitive family |
| `^REQ, ^AUTHENTICATION` | Completed singletons |
| `^REQ-000, ^REQ:0` | Pending allocation |
| `^REQ-010, ^REQ-100` | Completed IDs |
| `^REQ-, ^REQ., ^REQ:, ^REQ_, ^REQ--001, ^REQ/001` | Malformed, no definition |
| `REQ-001. or REQ-001:` | Recognized reference plus ordinary punctuation, when exact candidate/boundary permits |
| `REQ-001abc` | Never recognize a shorter substring |
| `REQ-001/REQ-002` | Two references, because each part is a numbered identifier (*refined*) |
| `docs/REQ-001, REQ-001.md, #REQ-001, x@REQ-001` | Path, file, fragment or address, no reference |
| `REQ-001--REQ-005` | Two references separated by a dash (*refined*) |
| `x^2, REQ^001` | Exponent, ordinary text (*refined*) |
| `^123, ^^REQ-001` | Malformed, no definition |
| `[[requirements#^REQ-001]], ![[requirements#^REQ-001]], [^REQ-001]` | Native/wikilink/footnote expression, not a Tracey definition |
| `escaped caret, inline/fenced code, math, comment` | Literal, no Tracey expression |

Reference tokenization uses the maximal eligible candidate, distinguishing terminal sentence punctuation from internal separators; no partial match of a longer valid identifier. Unknown-family candidates are not reference occurrences even if a conservative typo diagnostic is emitted. Definition anchors are removed for controlled relationship parsing before evaluating text. Escaped opening carets protect the associated token from bare-reference recognition too.

## Structural scope table

| Anchor associated with | Artifact scope |
|---|---|
| Document title | Entire document |
| ATX heading or Setext heading text | Entire corresponding section including subsections; terminates at next equal/higher heading or end |
| Paragraph | Entire paragraph, regardless of physical soft/hard line breaks |
| List item introduction | Entire list item including descendants; identified inner blocks own their references |
| Whole-list trailing detached anchor | Entire list |
| Table body row at outer first/last cell boundary | Entire row |
| Table caption or standalone trailing anchor | Entire table |
| Figure caption or trailing external anchor | Entire figure |
| Blockquote introduction/boundary or detached trailing anchor | Entire blockquote |
| Admonition title or detached trailing anchor | Entire admonition |
| Listing caption or detached trailing anchor outside fence | Entire listing/code block, not syntax inside code |
| Definition-list term | Entire definition-list item |
| Footnote content anchor | Entire footnote, not native footnote label syntax |
| Native MyST container anchor | Entire container |
| Ordinary anchored paragraph inside container | Paragraph, except explicitly specialized contexts above |
| Display equation or other explicitly supported structured block with external trailing anchor | Entire structured block |
| Detached anchor after ordinary paragraph; marker before a block separated by blank lines | Stray; warning, no artifact |
| Unsupported or ambiguous context | Diagnostic, no artifact |

Blank-line separation is allowed for structured detached trailing anchors only, never forward; attachment must be unambiguous and remain within the same structural container/document. A marker-only line within the same ordinary paragraph is a paragraph-boundary candidate, not a separate scope. Setext anchors on text are supported; a separate following anchor whose association cannot be determined must warn. No inferred hierarchy semantics. An identified parent may contain independently identified children: each occurrence belongs only to its innermost owner.

Protected contexts: inline/fenced/indented literal code, math content, comments, raw HTML/LaTeX, YAML frontmatter, native explicit targets, substitutions, strikethrough, URL/path/link/image destinations and text, wikilink/embeds, native footnote marker syntax, escaped anchors. Ordinary text in supported headings, emphasis, table cells and parsed MyST directive bodies remains eligible. The applicable nearest specialized structure takes precedence, never a partial line.

The following details are *refined*:

- Emphasis at the boundary of an element does not hide an anchor: `**^REQ-001 Title** text` identifies the paragraph.
- The first paragraph of a list item, quotation or footnote introduces it, whether the anchor is leading or trailing. The trailing anchor of the last paragraph of a quotation also identifies the quotation.
- The first heading identifies the document only if it is the only top-level heading.
- An anchor directly below a table, without a blank line, would become a row of the table. It is reported as ambiguous.
- Nothing except blank lines may separate a detached anchor from its element. Comments and native targets make the scope ambiguous.
- Rubrics, attributions and other elements that are not in the table are unsupported contexts.
- The results of substitutions are neither definitions nor references. Content of `only` and `ifconfig` cannot define artifacts, and its mentions are not references.
- Documents in other markups, `eval-rst` and virtual documents of other extensions are not interpreted.

## Relationships

~~~ebnf
declaration = [reference, whitespace], predicate, whitespace, targets, [terminator] ;
targets = reference, { separator, reference } ;
separator = "," | "&" | "+" | enabled_additive_conjunction ;
terminator = "." | ";" ;
~~~

Match complete eligible lines (after removing structural markers/defining anchors) or complete cells, normalized whitespace and case-insensitive predicate vocabulary, not case-insensitive IDs. Accept comma-plus-conjunction including Oxford comma. A row definition supplies the implicit cell subject, otherwise nearest enclosing identified scope. Recognized header predicates supply types for bare reference lists; compatible explicit direction may refine neutral header. Opposing typed directions/conflicting relations are invalid. Ordinary prose references still produce generic occurrences. A complete implicit declaration without owner is a diagnostic.

The following details are *refined*:

- A line is a declaration only if each of its identifiers is recognized as a reference. `See chapter 3.` and `Depends on weather.` remain prose.
- A rejected declaration makes no typed claim, but its mentions remain ordinary references.
- Below a relationship header, a hyphen or dash counts as empty. An invalid cell is reported if its row is an artifact or if it contains a reference.
- A declaration inside an artifact whose own definition is invalid or pending is ignored, because the definition is reported already.

Canonical directions: forward subject to target, inverse target to subject. Neutral vocabulary requires exactly one allowed orientation; if neither or both are permitted, warn/error rather than infer. Optional allowed family pairs validate direction; no type is inferred from identifier spelling alone. The vocabulary includes see/see also, satisfies/is satisfied by, verifies/is verified by, implements/is implemented by, depends on/is required by, supersedes/is superseded by, German equivalents and optional user phrases. See is distinct from verification/satisfaction. The default conjunctions are "and" and "und"; projects can add others. No inferred negation or natural-language qualifiers.

## Diagnostics

| Code suffix (tracey.) | Default | Condition |
|---|---|---|
| malformed_definition, misplaced_anchor, stray_identifier | Warning | Invalid token or placement; no semantic occurrence |
| multiple_definitions, ambiguous_scope | Error | Competing or duplicate scope definitions |
| duplicate_id, duplicate_number, anchor_collision | Error | Identity, numeric slot or native label conflict |
| undefined_reference, potential_typo | Warning | Known unresolved or conservative unknown-family suggestion |
| similar_definition, similar_family | Warning | Near-duplicate; valid identities retained |
| pending_allocation | Warning | Read-only build has pending allocation |
| allocation_conflict, allocation_write_failed | Error | Unsafe plan/snapshot or partial write |
| relationship_conflict, missing_subject, ambiguous_predicate, invalid_relationship_cell | Error | Invalid controlled relation |
| unsupported_context, repeated_definition | Error | Recognized but unsupported structural semantic state |
| inventory_unavailable, inventory_stale, inventory_authentication, missing_destination | Warning | External state incomplete |
| inventory_conflict, invalid_configuration | Error | Ambiguous/unsafe state |
| constraint_violation | Configured | Explicit coverage constraint not satisfied |

No unknown-family typo or similar-definition warning constitutes an occurrence, a relationship or an allocation request. Strict builds fail warnings; ordinary builds remain source-read-only. Allocator shall refuse invalid configuration, malformed anchors, duplicate slots or unsafe snapshots, even if ordinary preview could proceed.

The following details are *refined*:

- Any number of pending requests is allocated in one batch: in several blocks of a document, in several documents and in several families. Identical pending tokens are independent requests, not duplicate identities. Only one anchor per element is permitted, also for pending requests. One invalid request prevents the whole batch.
- A number that needs more digits than the width of its family is not truncated: `REQ-99` is followed by `REQ-100`.
- The allocation command returns 0 after success or if there is nothing to do, 1 if it refuses the plan or cannot write it completely, and 2 for invalid arguments or settings that prevent the documentation from being read.
- The export is also written if there are errors. It then contains the unaffected part of the model, all diagnostics and `"valid": false`.
- Similar identifiers are reported once per pair of families, not for each member. Identifiers without a number are compared as `similar_definition`.
- An unknown word is a potential typing error only if an artifact with the same number exists in a similar family.
- Similarity means a difference in case, in the delimiters, or by one edit within one segment, except for differences that usually are deliberate: the first letter, the last letter and digits.
- Unresolved references do not prevent the publication of a snapshot. Otherwise, two projects that refer to each other's new artifacts could never publish.
- Only `html` and `dirhtml` builds publish snapshots, because their pages are the destinations. Snapshots contain titles of headings and captions, but no other text.

## Acceptance and out of scope

Acceptance includes deterministic clean/incremental/parallel outputs, strict real HTML/PDF builds, exact links, protected parsing, safe source updates, Git inventory concurrency/failure tests, Linux/Windows matrix, actual tested wheel/sdist, and dogfooding. See [test specification](04-software-test-specification.md). Standalone mystmd, a language server, editor plugin, fuzzy semantic resolution, artifact transclusion, arbitrary NLP, central numbering service, product variants, external test-result execution, and automatic regulatory certification are not Release 1 commitments.
