# Definitions and references

```markdown
!REQ-001! Synchronize cameras.

See REQ-001.

!COMP-CAMERA-MANAGER! Camera management component.
```

A definition uses exactly one immediately adjacent exclamation mark on each side of the identifier. A bare matching identifier is a reference. The identifier must match a configured type pattern; use distinctive patterns. IDs are case-insensitively unique.

## Punctuation and authoring mistakes

| Source | Meaning |
|---|---|
| `!REQ-001!` | Definition |
| `REQ-001!` | Reference followed by punctuation |
| `!REQ-001` | Warning: missing closing delimiter |
| `! REQ-001!`, `!REQ-001 !`, `! REQ-001 !` | Warning: internal whitespace |
| `!!REQ-001!!` | Warning: repeated delimiters |
| `Important! REQ-001!` | Ordinary punctuation, reference, punctuation |

Malformed markers are never accepted, automatically repaired or interpreted as references. Allocation only completes valid paired requests. Use Markdown inline code to display a literal identifier without a reference; an escaped opening delimiter protects a definition-shaped expression. Native MyST and Sphinx references such as the `ref` role using the exposed normalized label remain available. Code examples and other protected contexts do not create Tracey occurrences.

See [syntax grammar](../02-system-requirements/04-syntax-grammar.md) for all boundary cases.
