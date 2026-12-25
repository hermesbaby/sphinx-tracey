# Validation and diagnostics

Errors invalidate affected semantic data; preview should remain useful where possible. Fatal configuration or allocation errors abort unsafe operations. Warnings fail strict Sphinx builds with -W. Stable diagnostic codes use the tracey prefix. Include source path/line/column and related location when available.

| Code | Default | Condition |
|---|---|---|
| tracey.duplicate_id | Error | Duplicate canonical identity |
| tracey.duplicate_number | Error | Duplicate numeric slot |
| tracey.invalid_configuration | Error | Invalid regex, template or settings |
| tracey.invalid_id | Error | Invalid recognized identity (e.g. invalid numeric construction) |
| tracey.malformed_definition | Warning | Recognized definition-shaped expression violates delimiter/whitespace rules; show expected syntax; create no semantic occurrence |
| tracey.ambiguous_type | Error | Multiple matching patterns |
| tracey.anchor_collision | Error | Native label/anchor collision |
| tracey.multiple_definitions_per_line | Error | Move second definition and associated text to next line |
| tracey.ambiguous_scope | Error | Identical/overlapping scopes or competing attachment |
| tracey.orphaned_definition | Error | No eligible forward target |
| tracey.unsupported_context | Error | Unsupported recognized scope or conditional content |
| tracey.repeated_definition | Error | Repeated inclusion |
| tracey.undefined_reference | Warning | Unresolved recognized reference |
| tracey.pending_allocation | Warning | Unnumbered definition in read-only mode |
| tracey.allocation_conflict | Error | Concurrent source modification |
| tracey.allocation_write_failed | Error | Write failure, report completed edits |
| tracey.relationship_conflict | Error | Header/cell or type/direction conflict |
| tracey.missing_subject | Error | Implicit declaration without owner |
| tracey.ambiguous_predicate | Error | Conflicting vocabulary/direction |
| tracey.invalid_relationship_cell | Error | Nonempty invalid cell in typed column |
| tracey.constraint_violation | Configured | Required relationship count missing |

Unreferenced objects, self-references and cycles in reference/typed graphs are allowed; containment cycles are impossible by scope invariant. No retirement-specific diagnostic. Suppression integrates with Sphinx where appropriate; exact fatal/error mapping to Sphinx logging is detailed design.

| Mode | Writes | Pending allocation | Invalid baseline |
|---|---|---|---|
| Live authoring | Explicit allocator only | Complete | Diagnose, preview if safe |
| Read-only preview | No | Warn | Diagnose |
| CI/release | No | Fail with -W | Fail |

Allocation must abort for invalid configuration, malformed definition warnings, duplicate existing IDs/slots, ambiguous plan, out-of-project symlinks or conflicting source snapshots. Validate all planned edits before writes; use atomic replacement per file and serialize cooperating allocators. On partial write failure stop, report exact completed edits and allow subsequent invocation to finish. Never claim transactional multi-file writes. Unsaved editor changes and independent branches are limitations.
