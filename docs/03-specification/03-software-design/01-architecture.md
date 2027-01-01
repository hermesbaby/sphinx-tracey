# Software architecture

## 1. Context and component model

The author writes MyST, embedded reStructuredText, CSV and graphical resources in a Git worktree. Sphinx/MyST parse source; Tracey interprets eligible syntax and structural scope, produces a registry and occurrence/edge model, and renders native references, views and exports. The optional Git adapter imports and publishes project/branch snapshots. The allocation CLI/pre-build workflow reuses the same recognition contract and is the only component authorized to edit source tokens.

~~~text
flowchart TD
    A["MyST, reStructuredText, CSV"] --> P["Definition-bearing source adapters"]
    F["PlantUML, Mermaid, SVG, Draw.io"] --> Q["Read-only graphical reference adapters"]
    Q --> X
    P --> D["Definitions and scope discovery"]
    I["Git inventory adapter"] --> R["Effective case-sensitive registry"]
    D --> R
    R --> X["References and relationship resolution"]
    P --> X
    R --> S["Similarity diagnostics"]
    X --> V["Native Sphinx rendering, views, JSON"]
    R --> N["Allocation planner"]
    N --> E["Explicit authoring write"]
    E --> A
    X --> I
~~~

This illustrates logical dependencies. The implemented Sphinx event integration is in extension.py; its compatibility and complete acceptance remain subject to the recorded gates. The registry and relationship core must be builder-independent. Generated links or labels from Tracey's own views or other protected content are not authored occurrences. REQ-050 explicitly admits eligible datatemplate-rendered document structures.

The VS Code extension in `editors/vscode/` is a separate consumer of the same authored sources, not a part of this processing chain (ADR-027). It has its own source readers and an index in memory. It shares no code and no state with the Sphinx extension; common expectations connect both implementations. It uses an `index.tracey.json` of a build only as an optional input.

## 2. Terminology and model

| Term                | Definition                                                                                                                                                                                              |
| :------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Identity            | Exact, case-sensitive full identifier; independent of location.                                                                                                                                         |
| Family              | Canonical key of numbered kind + segmented prefix, named kind + segments before the name, or singleton kind + exact single segment; delimiter kind is irrelevant to the key, not to the exact identity. |
| Numeric slot        | Family key plus integer suffix, independent of zero padding. Zero denotes pending request, not a completed slot.                                                                                        |
| Scope               | Whole eligible structural element associated with an authored definition; graphical file contents cannot define scopes.                                                                                 |
| Occurrence          | Authored bare reference and its source/instance provenance.                                                                                                                                             |
| Containment         | Strict structural inclusion metadata, not engineering trace.                                                                                                                                            |
| Typed edge          | Canonical source, relationship type, target, with authored occurrence evidence.                                                                                                                         |
| Snapshot            | Validated committed source revision of one project/branch, containing item inventory and resolvable metadata.                                                                                           |
| Effective inventory | Current local definitions plus exactly one selected external snapshot per project.                                                                                                                      |

The logical design stores definitions with authored ID, family kind/key, numeric suffix/width, document instance, physical source path, anchor range when available, structural scope and native destination. The collector records witnessed physical ranges and ordered scope fragments. The TIF writer serializes them with optional byte-reproducible content as described in ADR-015 and ADR-016. Parent metadata is the closest strictly enclosing identified scope. The model stores direct generic/typed edges and their provenance separately. It uses half-open internal offsets with one-based diagnostics; edits preserve physical UTF-8 bytes and line endings. A structural parent is never a semantic edge, and transitive edges are not inferred. Multi-hop query results are derived on demand, separately from the authored edge model. Physical resource occurrence, inclusion/placement and owner have independent representations: source identity (normalized path plus content version and format-native locator), authored occurrence, each document placement and resolved owner. CSV retains exact cell byte ranges; graphical locators may be XML element positions or diagram page/object IDs rather than editable byte ranges. All placements are retained even when canonical owner-target edges are deduplicated.
