# Authoring syntax

```markdown
!REQ-001! Synchronize cameras.

See REQ-001.

!REQ-CAMERA! New requirement.
!REQ-CAMERA-! Another allocation request.
```

A definition is an identifier enclosed by exactly one exclamation mark on each side, without intervening whitespace. A bare complete identifier matching a configured pattern is a reference. No alternative definition or reference notation is supported. Completed definitions are unique; requests are completed only in authoring mode.

The exclamation mark is easy to type on both US and German keyboards (Shift+1). The paired delimiters distinguish definitions from ordinary punctuation, for example `See REQ-001!`. A missing closing delimiter after a recognized opening delimiter produces a warning; malformed definitions produce neither a definition nor a reference. No whitespace tolerance, recovery as a reference, or automatic syntax correction is permitted.

Identifier patterns reserve their matching namespace in eligible document text. Use inline code for literal identifiers. Escaped opening delimiters, code, mathematics, URLs and native link contexts retain their protected behavior; see the [syntax grammar](../02-system-requirements/04-syntax-grammar.md). Native MyST and Sphinx syntax remains usable.
