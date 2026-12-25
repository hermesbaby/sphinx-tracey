# Acceptance criteria and generated views

## Required Release 1 directives

| Directive | Behavior |
|---|---|
| trace-next-id | All configured allocatable types, including empty spaces; per qualifier displays known spaces and unqualified space; explicit qualifier can request a new space; count, highest, next, gaps optionally; HTML copy button optional |
| trace-index | Linked object index with type, scope and parent |
| trace-list | Filtered object listing |
| trace-matrix | Direct relationship matrix, direction explicit; include missing rows and coverage of declared relationships |

Applicable common filters: types, qualifier, id-pattern (regex), document path pattern, scope, within, exclude-within, sort. Within/exclude-within select descendants; no special retirement semantics. Numeric-aware deterministic sort. Matrix source/target select row/column object types; incoming means canonical edge from column to row. Empty results render a useful empty view. Non-numbered types are excluded from allocation table. Generated links are not authored occurrences. Exact option validation and layout for large matrices are detailed-design tasks.

## Verification gates

| Gate | Expected outcome |
|---|---|
| Syntax | Strict paired exclamation definitions and bare references recognized once; malformed markers warn without occurrences or edits; ordinary punctuation and native Markdown remain intact; protected contexts ignored |
| Scope | Physical lines, partial paragraphs, structural scopes and forward attachment match specified ranges |
| Relationships | All accepted table styles and direction variants produce equal canonical edges |
| Allocation | Whole-corpus two-pass plan, stable existing IDs, unresolved slots reserved, only valid paired allocation requests completed; malformed markers prevent writes, unchanged bytes untouched, idempotent |
| Live workflow | Save → allocate → build → reload; bounded convergence |
| Rendering | HTML/PDF visible IDs and correct links, including native cross-document references |
| Rebuild | Add/delete/move/rename and config change: incremental equals clean model and affected outputs |
| Parallel | Serial equals parallel model |
| Export | Versioned deterministic JSON, source-relative provenance |
| CI | Invalid baseline fails, ordinary builds never write source |

Traceability: tests shall explicitly declare which TR-FR/TR-NFR requirements they verify. A relationship alone does not demonstrate a passing result. See the [test strategy](../06-test-specification/index.md).
