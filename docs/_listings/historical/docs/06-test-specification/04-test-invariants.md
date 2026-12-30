# Test invariants

| Invariant | Expected behavior |
|---|---|
| Idempotence | allocate(allocate(source)) = allocate(source) |
| Stability | Completed IDs never change during allocation |
| Uniqueness | No duplicate canonical ID or numeric slot |
| Source integrity | Only pending tokens change; normal build no source writes |
| Order independence | Registry/edges independent of parse order |
| Builder independence | Equivalent canonical models for HTML/PDF |
| Incremental/parallel equivalence | Same model and affected links as clean/serial |
| Scope forest | Strict nesting or disjoint, no partial overlap/aliases |
| Ownership | Innermost identified scope, preceding text excluded |
| Escapes | No object/reference created in protected contexts |
| Strict syntax | Malformed definition-shaped spans warn, create no semantic occurrence or allocation request and are never repaired |
| Punctuation | Trailing exclamation marks after bare IDs remain punctuation; ordinary punctuation and native syntax are not mistaken for definition markers |
| Semantic equivalence | Active/passive/neutral and table styles normalize equally |
| Provenance | Duplicate edge declarations retain each occurrence |
| Generated independence | Adding a matrix creates no authored edges |
| Safe coverage | Generic mentions/containment/negation do not create verification |
| Allocation safety | Undefined-reference slots not reassigned |

Test results and quantitative performance evidence must be added after execution.
