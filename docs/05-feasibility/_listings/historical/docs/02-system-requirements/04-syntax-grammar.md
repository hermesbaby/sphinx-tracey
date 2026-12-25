# Syntax grammar

```ebnf
expression = definition | reference ;
definition = "!", (complete_id | allocation_request), "!" ;
reference = complete_id ;
identifier_candidate = ? [A-Za-z0-9_][A-Za-z0-9_-]* ? ;
```

The two definition delimiters are literal, unescaped single ASCII exclamation marks. Both are mandatory and immediately adjacent to the identifier; neither inside whitespace nor repeated delimiters are accepted. No compatibility mode, alternative delimiters or normalization of malformed syntax. A complete identifier matches exactly one configured complete pattern. Allocation requests match exactly one configured allocation pattern and are never references.

Consume complete candidates before pattern classification; never accept a shorter prefix of an invalid longer candidate. The default numbered form is PREFIX[-QUALIFIER...]-NUMBER; each qualifier segment contains a letter, number is ASCII decimal digits. Requests omit the number and may end in one hyphen. The lexical character set is ASCII letters, digits, underscore and hyphen; custom full-match patterns can narrow it. No dots, slashes, whitespace or Unicode letters in identifiers initially.

## Boundaries and precedence

- Recognition is limited to eligible parsed contexts described in [compatibility](08-compatibility.md), using source-aware token boundaries and excluding native Markdown/MyST syntax. A candidate must not be a substring of a longer word or identifier (including adjacent Unicode word characters); identifier characters include underscore and hyphen.
- An opening exclamation mark must be at a token boundary: not attached to a preceding word/identifier, and not part of a run of exclamation marks. A closing delimiter is not followed immediately by another exclamation mark or word/identifier character. Native Markdown escapes are respected. Markers do not span physical lines.
- Classify complete valid definitions and recognizable malformed definition-shaped spans before bare references. Consume a malformed span as ordinary text with a diagnostic; do not extract a reference from within it. A bare complete identifier can be followed by ordinary punctuation, including one or more exclamation marks.
- A separated exclamation mark followed by a matching candidate and a closing exclamation mark at an eligible boundary is a whitespace error, not a valid definition. An isolated exclamation mark followed by whitespace and a candidate with no closing delimiter is ordinary punctuation plus a reference (if the candidate is a complete ID). An exclamation mark ending a preceding word is punctuation, not an opening delimiter.
- An unmatched pattern is not an identifier; punctuation surrounding ordinary words is not diagnosed. Ambiguous classification is an error. Recognized references with no definition are unresolved, not ignored.
- Old hash-based Tracey expressions are not supported. They never define an artifact; do not treat their prefixed forms as an alternative reference notation. Native Markdown heading markers, links and attributes retain their meanings.

## Lexical decision table

Examples assume numbered REQ, an allocatable CAMERA qualifier, and no pattern matching UNKNOWN or Hello.

| Source | Result |
|---|---|
| `!REQ-001!` | completed definition |
| `!REQ!`, `!REQ-!`, `!REQ-CAMERA!`, `!REQ-CAMERA-!` | pending allocation |
| `REQ-001` | bare reference |
| `REQ-001.`, `REQ-001!`, `REQ-001!!` | reference then punctuation |
| `(REQ-001)` | reference in parentheses |
| `REQ-001/002` | reference then literal /002, outside protected path/URL contexts |
| `REQ-001abc`, `abcREQ-001`, `éREQ-001` | no partial match |
| `# REQ-001` | native heading with a bare reference |
| `!REQ-001`, `!REQ-001.`, `!REQ-` | warning: missing closing delimiter; no occurrence |
| `! REQ-001!`, `!REQ-001 !`, `! REQ-001 !` | warning: internal whitespace; no occurrence |
| `!!REQ-001!!`, `!REQ-001!!` | warning: repeated delimiters; no occurrence |
| `! REQ-001` | ordinary punctuation then reference |
| `Important! REQ-001!` | ordinary punctuation, reference, ordinary punctuation |
| `!Hello!`, `!UNKNOWN-001!` | literal unless configured |
| `\!REQ-001!` | escaped literal; no occurrence |
| `REQ-001\!` | reference then escaped punctuation |
| Identifier in inline code | literal; no occurrence |
| `![Camera](camera.svg)` | native Markdown image; no Tracey expression |
| `#{REQ-001}`, `#REQ-001` | obsolete syntax, not Tracey expressions |

## Diagnostics and literal text

A recognized opening delimiter without its mandatory closing delimiter, whitespace inside recognizable paired delimiters, or repeated delimiters produces `tracey.malformed_definition` (warning). Report the source span and an example of the expected spelling. An opening delimiter escaped using native Markdown backslash escaping protects the associated definition-shaped expression from Tracey recognition, including its inner identifier. Use inline code for literal bare identifiers; a backslash before an ordinary letter is not an identifier escape. No malformed token is corrected or allocated.

Recognition operates in eligible parsed contexts, not via global search-and-replace. Native Markdown links are not rewritten. Allocation requests are never valid targets until completed.

Relationship declarations have their own lexical grammar in [relationship resolution](06-relationship-resolution.md).
