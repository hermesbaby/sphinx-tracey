# Alternatives considered

| Alternative | Outcome and rationale |
|---|---|
| First occurrence of regex-matching text defines identity | Rejected: ordering and prose ambiguity |
| Heading prefix or table ID column convention | Insufficient alone; not uniform across structures |
| Bold identifier defines identity | Rejected: formatting cannot be used independently |
| `:ID:` | Rejected: native MyST field lists and directive options |
| `ID:` or `:ID` | Rejected: punctuation ambiguity or asymmetric delimiters |
| `=ID=`, `#ID#`, `+ID+` | Considered; less preferred than symmetric exclamation marks |
| Native MyST labels only | Valuable interoperability, but insufficient visibility and scope semantics |
| Reuse `{#ID}` | Rejected: conflicts with attrs_inline and attrs_block |
| `#{ID}` / `#ID` | Superseded: more typing and explicit reference prefix unnecessary |
| `!ID!` / `ID` | Selected: symmetric delimiters, identical Shift+1 on US/DE keyboards, natural references; parser compatibility to verify |
| Natural-language sentence scoping | Rejected: punctuation and language ambiguity |
| Unrestricted keyword inference | Rejected: negation/conditional false positives |
| Dedicated relationship marker such as @satisfies | Not selected: controlled lexical declarations suffice |
| Build always edits sources | Rejected: reproducibility and CI |
| Separate central allocation service | Rejected: unnecessary infrastructure |
| Persistent retirement registry | Rejected: ordinary documentation retains IDs |
| Editor extension only | Deferred: sphinx-autobuild is primary workflow |

The architecture decisions retain additional rationale: [ADRs](../03-software-architecture/09-architecture-decisions/index.md).
