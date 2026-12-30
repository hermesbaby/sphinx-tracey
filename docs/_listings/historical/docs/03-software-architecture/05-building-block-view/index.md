# Building-block view

![Preliminary building blocks](_figures/building-block-view.svg)

| Component | Responsibility |
|---|---|
| Parser adapter | Eligible expressions, physical offsets and structural context |
| Classifier | Full-match type and request patterns |
| Scope resolver | Structural and lexical association, containment forest |
| Registry | Canonical keys, labels, per-document records |
| Reference/relationship resolver | Occurrences, vocabulary, type signatures, canonical edges |
| Allocator/source editor | Whole-corpus number plans and minimal edits |
| Sphinx adapter | Lifecycle, pending xrefs, builder integration |
| View generator/exporter | Native document nodes and deterministic JSON |
| Validator | Stable diagnostic codes |

Interfaces are provisional; do not assume custom MyST parser plugins are publicly supported.
