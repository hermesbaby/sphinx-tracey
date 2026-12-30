# Scope model

Scopes are derived from structural elements and physical source positions. There is no notion of a natural-language sentence.

```markdown
## !SPEC-001! Camera subsystem

!REQ-001!
The system shall synchronize all cameras.
!CON-001! Maximum deviation: 1 ms.
!CON-002! Timestamp resolution: 100 µs.
```

![Nested section, paragraph and line scopes](_figures/scope-hierarchy.svg)

A standalone definition within a paragraph identifies the remainder of that paragraph. A definition followed by text identifies the remainder of that physical line. A marker-only paragraph attaches forward to the next eligible structural element, even across blank lines. A definition before a heading is equivalent to one inside the heading. Native MyST div containers provide explicit multi-block boundaries.

Containment forms a forest of identified scopes: disjoint or strictly nested, never partially overlapping or identical. The nearest enclosing identified scope owns a reference. Unlabeled structural intermediates do not interrupt containment. The toctree does not create containment across documents.

![Disjoint, nested and overlapping scopes](_figures/scope-invariants.svg)

See the normative [scope decision table](../02-system-requirements/05-scope-resolution.md).
