# Scopes

```markdown
!REQ-001!
First line.
Second line.

Introductory text. !REQ-002! Only this remainder is in scope.
Other text.

!REQ-003!

Following paragraph.

!SPEC-001!
## Camera subsystem
```

Physical lines, not sentences. A standalone marker inside a paragraph identifies its remainder; marker-only paragraph attaches forward. Headings, list items, table rows and native div containers support larger scopes. Use visual wrapping instead of physical reflow for line-scoped text. See [scope rules](../02-system-requirements/05-scope-resolution.md).
