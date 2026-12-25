# Test dimensions

| Dimension | Variants |
|---|---|
| Expression | strictly paired definition, bare reference, paired pending request, missing/repeated delimiter, whitespace inside delimiters, escaped opening delimiter, punctuation, nonmatching identifier, token boundaries |
| ID | numbered/non-numbered, qualifier, optional hyphen, collision, case, zero padding |
| Scope | title, section, paragraph, partial paragraph, line, list, row, container, caption |
| Position | start/middle/end, blank-line forward attachment, nested |
| Formatting | bold, italic, code, math, links, comments, raw, attrs |
| Relationship | implicit/explicit, forward/inverse/neutral, see, multiple targets, conflicting type |
| Table | cell predicate, header predicate, multi/mixed, redundant/conflicting, empty |
| Language | EN/DE, punctuation, known/unknown/permissive conjunction, ambiguous phrase |
| Corpus | local, cross-doc, include, repeated include, excluded, conditional |
| Resolution | valid, forward, unresolved, duplicate |
| Builder | HTML, LaTeX/PDF |
| Lifecycle | clean, incremental, parallel, config change |
| Allocation | none, batch, sequential/first-free, per-type/qualifier, reserved references, failure |
| Editing | LF/CRLF, UTF-8, saved conflict, no-op, watcher convergence |

Fixtures should include input.md, conf.py, expected-model.json, expected-diagnostics.json and expected-source.md where relevant; link fixture files from the case specification. Actual fixture creation and case reduction remain outstanding.
