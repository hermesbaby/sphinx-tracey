# Relationship resolution

Three independent layers: containment; generic authored reference occurrences and deduplicated generic edges; explicitly declared typed edges. No semantic inference from containment or type alone. No natural-language sentence parsing.

## Declaration grammar

```ebnf
declaration = [reference, whitespace], predicate, whitespace, targets, [terminator] ;
targets = reference, {separator, reference} ;
separator = "," | "&" | "+" | enabled_additive_conjunction ;
terminator = "." | ";" ;
```

Allow normalized whitespace, case-insensitive predicate matching and conventional comma-plus-conjunction (including Oxford comma). Use bare recognized identifier tokens as references; a reference followed by ordinary punctuation remains a generic occurrence unless the complete declaration matches the grammar. The declaration must occupy a complete eligible physical line after removing structural prefixes (list marker, introducing definition), or a complete eligible table cell. Use exact configured phrases, not substrings. The same target-list grammar applies to inherited predicates. Optional arbitrary single-word separator mode is disabled by default; enabling it intentionally interprets all such words additively, including potentially misleading words. No inferred negation or natural-language interpretation.

| Example | Result |
|---|---|
| `Satisfies REQ-001` | Implicit subject from innermost identified scope |
| `SPEC-001 satisfies REQ-001` | Explicit subject |
| `REQ-001 is satisfied by SPEC-001` | Inverse canonical edge SPEC-001 → REQ-001 |
| `Verification TC-001` | Neutral; infer direction if exactly one permitted |
| `See ADR-001` | Explicit see edge, not satisfaction or verification |
| `Does not satisfy REQ-001` | Generic reference only |
| `May satisfy REQ-001` | Generic reference only |
| `Satisfies REQ-001 if enabled` | Generic reference only |
| `This design satisfies REQ-001` | Generic reference only under controlled grammar |

A complete implicit declaration with no owner is a diagnostic. Both endpoints must resolve. An unresolved target creates a reference occurrence and diagnostic, not a valid typed edge. Canonical direction:
- Forward: subject → target; inverse: target → subject; validate allowed ordered pairs.
- Neutral: exactly one allowed orientation required. If both or neither are possible, diagnose ambiguity or invalid types. With unrestricted pairs, neutral is ambiguous.
- Explicit grammatical direction conflicting with configured types is an error, never silently reversed.
- Same-type directed relationships require explicit direction if type information cannot disambiguate.

Language packs and custom vocabulary specify canonical type and forward/inverse/neutral phrase classes. Multiple languages may be enabled; conflicting normalized phrases are errors. Suggested vocabulary: see/see also, satisfy/satisfies/satisfied by/is satisfied by, verify/verifies/verified by/is verified by, implement/implements/implemented by/is implemented by, depend on/depends on/required by/is required by, supersede/supersedes/superseded by/is superseded by. German equivalents are configurable; no hardcoded domain metamodel.

## Table declarations

Every supported style works simultaneously:
```markdown
| ID | Description | Traceability |
|---|---|---|
| !SPEC-001! | PTP | Satisfies REQ-001 |

| ID | Description | Satisfies |
|---|---|---|
| !SPEC-001! | PTP | REQ-001 |

| ID | Description | Satisfies | Depends on | Verified by |
|---|---|---|---|---|
| !SPEC-001! | PTP | REQ-001, REQ-002 | ADR-001 | TC-001 and TC-002 |

| ID | Verification | Other relationships |
|---|---|---|
| !REQ-001! | TC-001 & TC-002 | See ADR-001 |
```

The examples are independent. Header matching is exact after case and whitespace normalization. Generic headers permit complete explicit declarations. Recognized headers supply predicates to reference lists. A compatible explicit predicate is accepted redundantly; neutral header may be refined by a compatible explicit direction. Conflicting type/direction is an error with correction guidance. Empty cells yield no edges; malformed nonempty relationship cells yield diagnostics. Row definition supplies subject, otherwise nearest enclosing identified scope; missing subject is diagnosed. Explicit cell subjects follow the common declaration grammar. Multi-row/spanning header behavior is not promised until feasibility/design resolves it.

## Canonical model

Each valid edge is keyed by canonical source ID, relationship key, canonical target ID. Retain all declaration occurrences, matched expressions, source ranges, direction and linked reference occurrences. Generic references remain separately recorded, including explicit subjects. Deduplicate equivalent direct edges, not occurrences. Compute transitive reachability only on request. Do not equate relationship coverage to test execution.

Optional consistency constraints check minimum direct incoming/outgoing counts for selected object types/related types; filtering excludes irrelevant populations without retirement-specific logic.
