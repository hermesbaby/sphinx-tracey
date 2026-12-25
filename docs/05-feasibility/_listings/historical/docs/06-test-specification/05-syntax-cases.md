# Syntax verification cases

**Status:** specified, not executed. These cases are for the current notation, not the historical feasibility probe.

Run each row as an independent Markdown input in an eligible ordinary paragraph unless otherwise stated. Configure numbered REQ, numbered TC, and non-numbered COMP with distinctive full-match patterns. For reference cases, define the referenced ID in a separate fixture document unless the case explicitly tests unresolved references. Inspect parsed occurrences, diagnostics, source ranges, rendered text and links. Malformed spans must create zero semantic occurrences and no edits even in live allocation mode.

| Case | Input | Expected |
|---|---|---|
| !TR-TC-001! | `!REQ-001! Synchronize.` | One definition, no reference, no warning |
| !TR-TC-002! | `See REQ-001!` | One reference, trailing punctuation retained |
| !TR-TC-003! | `!REQ-001` | One malformed-definition warning; no occurrence |
| !TR-TC-004! | `! REQ-001!` | One malformed-definition warning; no occurrence |
| !TR-TC-005! | `!REQ-001 !` | One malformed-definition warning; no occurrence |
| !TR-TC-006! | `! REQ-001 !` | One malformed-definition warning; no occurrence |
| !TR-TC-007! | `!!REQ-001!!` and independently `!REQ-001!!` | One malformed-definition warning in each; no occurrence |
| !TR-TC-008! | `Important! REQ-001!` | One reference; ordinary punctuation retained; no malformed warning |
| !TR-TC-009! | `! REQ-001` | One reference; ordinary punctuation retained |
| !TR-TC-010! | `!REQ!`, independently `!REQ-!`, `!REQ-CAMERA!`, `!REQ-CAMERA-!` | Pending allocation; completed token retains both delimiters |
| !TR-TC-011! | `!REQ-` | Malformed warning, no allocation; allocator aborts before writes |
| !TR-TC-012! | `REQ-001abc`, `abcREQ-001`, `éREQ-001` | No partial occurrence |
| !TR-TC-013! | `!Hello!`, `!UNKNOWN-001!` | Ordinary text; no diagnostics when unmatched |
| !TR-TC-014! | `\!REQ-001!` | Literal escaped expression, no occurrence |
| !TR-TC-015! | `![REQ-001](image.svg)`, `[REQ-001](target.md)` | Normal image/link, no custom occurrence |
| !TR-TC-016! | Inline code containing `!REQ-001!` or `REQ-001` | No occurrence |
| !TR-TC-017! | `## !REQ-001! Title` | Section definition, ordinary heading |
| !TR-TC-018! | Table row ID cell `!REQ-001!` and body cell `TC-001` | Row definition, reference owned by row |
| !TR-TC-019! | `REQ-008` with no definition, plus a valid pending request in another paragraph | Unresolved reference warning; slot 008 reserved during allocation |
| !TR-TC-020! | `#{REQ-001}`, `#REQ-001` | Former syntax does not create a Tracey definition or reference |
| !TR-TC-021! | `!COMP-CAMERA-MANAGER!` | Non-numbered definition |
| !TR-TC-022! | `REQ-001!!`, `REQ-001\!` | Reference plus punctuation; no malformed warning |
| !TR-TC-023! | A valid pending request and a malformed definition in separate documents | Warning for malformed definition; no allocation writes to either file |

Cases cover TR-FR-001, TR-FR-002, TR-FR-003, TR-FR-004, TR-FR-026, TR-FR-037, TR-FR-079, TR-FR-084, TR-FR-091, TR-FR-092 and TR-NFR-003. Repeat representative cases with the optional MyST extensions enabled, including native directives and options, attributes, field lists, definition lists, colon fences and substitutions; repeat heading/table and protected-context cases for HTML and PDF. Validate ordinary punctuation and diagnostic source offsets in both LF and CRLF fixtures. Implement automated assertions during verification; no results are claimed.
