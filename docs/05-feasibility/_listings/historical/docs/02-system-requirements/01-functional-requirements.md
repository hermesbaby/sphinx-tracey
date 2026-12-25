# Functional requirements

Normative requirements. IDs retain the earlier provisional numbering through TR-FR-067; TR-FR-068 onward consolidate later decisions. Detailed clauses in this SyRS supplement these requirements.

## !TR-FR-001! Explicit definitions

The extension shall recognize only `!IDENTIFIER!` as a Tracey definition: exactly one unescaped exclamation mark on each side, no intervening whitespace, a full configured pattern match and valid token boundaries. Establish identity, scope and anchor for a completed definition.

## !TR-FR-002! Bare references

The extension shall recognize a bare complete identifier matching a configured pattern in eligible text, resolve it project-wide and display it with a hyperlink where supported. A trailing exclamation mark alone is punctuation, not a definition.

## !TR-FR-003! Escaping

The extension shall preserve protected contexts. Inline code shall render literal identifiers without creating definitions or references. An escaped opening exclamation mark shall suppress recognition of its associated definition-shaped expression; preserve normal Markdown escape rendering.

## !TR-FR-004! Configurable classification

The extension shall classify complete identifier candidates by exactly one configured full-match pattern; no hardcoded object types.

## !TR-FR-005! Unique identity

The extension shall enforce case-insensitive project-wide identity uniqueness, independent of file, title, position and builder; preserve original spelling.

## !TR-FR-006! Content scope

The extension shall associate every completed definition with a content scope according to the normative scope rules, independently of anchor placement.

## !TR-FR-007! Visible definitions

The extension shall render definition IDs visibly using configurable formatting, default `[{id}]`.

## !TR-FR-008! Visible references

The extension shall render resolved reference IDs visibly using configurable formatting, default `{id}`; suppress links in restricted contexts when needed.

## !TR-FR-009! Output formats

The extension shall support equivalent HTML and LaTeX/PDF semantics and working destinations where supported.

## !TR-FR-010! Native references

The extension shall register native Sphinx labels and anchors by default; enable standard cross-reference mechanisms and inventory export.

## !TR-FR-011! Object registry

The extension shall maintain a project-wide registry with original ID, canonical key, type, optional qualifier/number, document, source range, anchor, scope and parent.

## !TR-FR-012! Reference relationships

The extension shall collect generic directed references from the owning scope to resolved targets; keep all occurrences and deduplicate edges.

## !TR-FR-013! Validation

The extension shall validate the complete project model and emit stable actionable diagnostics according to the diagnostic specification.

## !TR-FR-014! Machine-readable export

The extension shall export a deterministic, versioned JSON model including objects, scopes, occurrences, direct edges, containment and diagnostics.

## !TR-FR-015! Qualifiers

The extension shall support optional qualifiers in identifiers.

## !TR-FR-016! Number extraction

The extension shall support named regex capture groups for number and qualifier for allocatable types.

## !TR-FR-017! Number spaces

The extension shall support per-type and per-type-plus-qualifier number spaces.

## !TR-FR-018! Numeric uniqueness

The extension shall enforce uniqueness of integer slots in a number space irrespective of zero padding.

## !TR-FR-019! Next number

The extension shall calculate first free and next sequential numbers from occupied slots.

## !TR-FR-020! Allocation directive

The extension shall provide trace-next-id for configured allocatable number spaces.

## !TR-FR-021! Empty spaces

The extension shall include configured numbered types with no definitions and start at the configured initial value.

## !TR-FR-022! Formatting numbers

The extension shall support configurable minimum digit width and initial numeric value; permit growth beyond minimum width when the pattern permits.

## !TR-FR-023! Qualifier filtering

The extension shall support qualifier filtering in applicable generated views.

## !TR-FR-024! Allocation consistency

The extension shall base suggestions on the complete effective source corpus, independent of document processing order or incremental state.

## !TR-FR-025! Identifier generation

Generated candidates shall conform to the configured complete pattern and uniqueness rules.

## !TR-FR-026! Allocation requests

The extension shall support unnumbered definition requests with or without a trailing hyphen for allocatable types, strictly enclosed by exclamation marks (e.g. `!REQ!` and `!REQ-!`).

## !TR-FR-027! Allocation scope

The extension shall determine the number space for each allocation request according to its type and qualifier.

## !TR-FR-028! Batch allocation

The extension shall support multiple pending requests in one invocation; reserve newly assigned numbers in memory.

## !TR-FR-029! Source completion

The extension shall persist completed identifiers in saved source files only during explicit authoring operations.

## !TR-FR-030! CLI

The extension shall provide a standalone sphinx-tracey allocation command.

## !TR-FR-031! Dry run

The extension shall provide a read-only preview of proposed source edits.

## !TR-FR-032! Deterministic order

The extension shall sort allocation requests by normalized project-relative source path and source position.

## !TR-FR-033! Stable identity

The extension shall never renumber or rename a completed identifier automatically.

## !TR-FR-034! Optional build integration

The extension shall support explicit opt-in allocation before ordinary Sphinx document reading, sharing the CLI allocator.

## !TR-FR-035! Pending definitions

The extension shall detect pending allocations during read-only builds and render a visible marker plus diagnostic.

## !TR-FR-036! Idempotence

Repeated allocation of unchanged completed input shall make no changes.

## !TR-FR-037! Source preservation

The extension shall replace only recognized pending definition tokens, preserving other bytes, encoding, line endings and formatting.

## !TR-FR-038! Shared allocation core

The extension shall use one allocator and one syntax recognition contract for all interfaces.

## !TR-FR-039! Live authoring

The extension shall support the sphinx-autobuild workflow.

## !TR-FR-040! Pre-build allocation

The extension shall support invocation of allocation before the next build parses sources.

## !TR-FR-041! Automatic completion on save

In live authoring mode, saving a source containing allocation requests shall initiate completion via the watcher workflow.

## !TR-FR-042! Convergence

Allocation shall not create infinite rebuild cycles.

## !TR-FR-043! Minimal writes

The extension shall never write or touch unchanged files.

## !TR-FR-044! Concurrent modification

The extension shall use source snapshots and project-level locking among cooperating allocators; detect conflicting saved file changes and report them.

## !TR-FR-045! Read-only ordinary builds

The extension shall do not modify source during ordinary preview or release builds.

## !TR-FR-046! Complete corpus

The extension shall scan effective Sphinx sources, including supported includes and unchanged documents, excluding unrelated or excluded files.

## !TR-FR-047! Immediate availability

Completed identifiers shall be available to the following Sphinx build.

## !TR-FR-048! Paragraph scope

A standalone marker within a paragraph shall identify the remainder of the paragraph beginning at that marker.

## !TR-FR-049! Physical line scope

An inline definition followed by text in an ordinary paragraph shall identify the remainder of that physical line.

## !TR-FR-050! Language independence

The extension shall do not interpret sentences, punctuation or natural-language meaning when computing scopes.

## !TR-FR-051! Nested scopes

The extension shall permit paragraph and partial-paragraph scopes to contain line and strictly nested partial-paragraph scopes.

## !TR-FR-052! Reference ownership

The extension shall attribute occurrences to the innermost containing identified scope.

## !TR-FR-053! Structural precedence

The extension shall apply specialized structural associations before ordinary line and paragraph scope rules.

## !TR-FR-054! Source positions

The extension shall preserve physical source line boundaries and source ranges for expressions and scopes.

## !TR-FR-055! Visual wrapping

The extension shall do not change semantics because of visual wrapping or output-builder line breaking.

## !TR-FR-056! Multiple definitions per line

The extension shall reject multiple definitions on one physical source line, with guidance to move the second definition and associated text to the next line.

## !TR-FR-057! Cell declarations

The extension shall support explicit relationship declarations within table cells.

## !TR-FR-058! Relationship headers

The extension shall recognize exact configured relationship predicates in table column headers.

## !TR-FR-059! Header inheritance

The extension shall inherit the applicable header predicate in reference-list cells.

## !TR-FR-060! Multiple columns

The extension shall support multiple relationship columns in one table.

## !TR-FR-061! Mixed styles

The extension shall permit explicit and inherited declarations in the same table.

## !TR-FR-062! Shared target grammar

The extension shall use a common multi-target grammar with supported separators for ordinary declarations and table cells.

## !TR-FR-063! Neutral headers

The extension shall support type-directed resolution for neutral header phrases.

## !TR-FR-064! Redundant predicates

The extension shall accept redundant compatible cell and header declarations.

## !TR-FR-065! Conflicting predicates

The extension shall report conflicting header and cell relationship types or directions with actionable diagnostics.

## !TR-FR-066! Empty cells

Empty relationship cells shall produce no relationships.

## !TR-FR-067! Semantic equivalence

Equivalent authoring styles shall produce identical canonical edges.

## !TR-FR-068! Typed declarations

The extension shall recognize complete controlled lexical declarations with implicit subject, explicit subject or inverse phrase; never infer from unrestricted prose.

## !TR-FR-069! Canonical direction

The extension shall normalize forward/inverse declarations and infer neutral direction only when exactly one configured type orientation is permitted; reject conflicts.

## !TR-FR-070! Multilingual vocabulary

The extension shall support configurable forward, inverse and neutral vocabulary and multiple explicit authoring language packs independent of output language.

## !TR-FR-071! See relationships

The extension shall support an explicit `see` relationship distinct from generic references and excluded from satisfaction/verification coverage.

## !TR-FR-072! Relationship provenance

The extension shall deduplicate typed edges by canonical source, relation and target; preserve each declaration occurrence and its references.

## !TR-FR-073! Forward attachment

The extension shall attach marker-only paragraphs to the next eligible block within the structural boundary, skipping blank lines and nonrendered comments; render at canonical attachment point.

## !TR-FR-074! Heading equivalence

A preceding standalone definition and one within the associated heading shall yield equivalent identity, scope, hierarchy and rendering, except source provenance.

## !TR-FR-075! Explicit containers

The extension shall support native MyST div containers as explicit scope delimiters.

## !TR-FR-076! Containment forest

The extension shall derive immediate parents from strict scope inclusion; reject identical and partially overlapping scopes and exclude toctree links from containment.

## !TR-FR-077! Optional numbering

The extension shall support non-numbered types without allocation behavior.

## !TR-FR-078! Manual retirement

The extension shall treat definitions in retirement chapters exactly as ordinary objects; no special retirement mechanism.

## !TR-FR-079! Reserved reference slots

The extension shall do not allocate numeric slots occupied by unresolved recognized references.

## !TR-FR-080! Relationship endpoints

The extension shall require both endpoints to resolve and satisfy configured type signatures before producing a valid canonical typed edge.

## !TR-FR-081! Generated views

Provide trace-index, trace-list and trace-matrix with common filtering and deterministic ordering; generated hyperlinks shall not create authored edges.

## !TR-FR-082! Constraints

The extension shall support optional user-configured minimum counts of direct typed relationships by direction and related type.

## !TR-FR-083! No inferred coverage

The extension shall do not treat containment or generic references as satisfaction or verification; declared verification is not a successful test result.

## !TR-FR-084! Protected contexts

The extension shall do not recognize expressions in excluded contexts; prevent nested hyperlinks.

## !TR-FR-085! Repeated inclusion

The extension shall reject repeated instantiation of a definition through inclusion.

## !TR-FR-086! Conditional content

The extension shall reject builder-dependent authored definitions and relationships/references in Release 1; generated/substitution-produced IDs are not supported.

## !TR-FR-087! Explicit subject provenance

The extension shall explicit subjects set typed-edge endpoints without changing the enclosing structural ownership of reference occurrences.

## !TR-FR-088! Direct edges

The extension shall store direct authored edges only; calculate transitive reachability on demand.

## !TR-FR-089! Native occurrences

The extension shall collect explicitly authored native references resolving to Tracey objects by default; exclude generated and navigation links.

## !TR-FR-090! Sorting and filtering

The extension shall apply common type, qualifier, ID pattern, document, scope and containment filters where relevant; use deterministic numeric-aware ordering.

## !TR-FR-091! Malformed definition diagnostics

The extension shall warn when a recognized opening delimiter is missing its mandatory adjacent closing delimiter, or when an otherwise recognizable definition-shaped expression contains intervening whitespace or repeated delimiters, as specified by the syntax grammar. Include location and expected syntax. Malformed expressions shall create neither definitions, references nor allocation requests. Never accept, repair or reinterpret malformed syntax.

## !TR-FR-092! Punctuation and token boundaries

The extension shall distinguish ordinary exclamation marks from definition delimiters according to the syntax grammar and valid token boundaries. Scan complete candidates, never a partial match. Do not warn about ordinary punctuation or unmatched text that does not match a configured identifier or allocation-request pattern.
