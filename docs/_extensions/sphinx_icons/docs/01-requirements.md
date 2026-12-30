# Requirements

## Authoring

^ICON-001 — Complete provider

: The extension shall resolve every canonical icon name in the configured, version-pinned Lucide release.

^ICON-009 — Explicit named role

: The extension shall expose the `icon` role using Lucide's canonical names in MyST and reStructuredText. No per-icon configuration shall be required. Unicode-to-icon mappings are outside scope.

^ICON-010 — Presentation

: The extension shall support icons in headings, running text, lists, table cells and admonitions, with default size proportional to the surrounding font and suitable baseline alignment. It shall support optional size, color, stroke width and named styles. Decorative icons shall not replace meaningful text, alter heading identity or pollute plain-text PDF bookmarks.

^ICON-011 — Catalog and diagnostics

: The extension shall provide an automatically generated catalog of the pinned icon family and report an unknown icon name or invalid option with its source location. A strict build shall fail on such a diagnostic.

## Assets and offline operation

^ICON-002 — External source distribution

: The extension shall obtain the complete icon library from a version-pinned upstream Lucide distribution whose integrity is verified against a recorded digest. It shall not maintain redundant copies of the upstream SVG assets in its own source directory.

^ICON-003 — On-demand rendering

: The extension shall resolve and copy referenced icon assets into the build output on demand and convert them where required by the builder. Within a build, identical rendering inputs shall reuse the same artifact. A normal build shall not copy unreferenced icons; an explicit catalog may reference the complete family.

^ICON-004 — Offline publication

: Every supported rendered publication shall be readable offline without access to externally hosted rendering resources, including icon assets. External navigation hyperlinks may remain, but the publication's rendering and reading shall not depend on their availability.

^ICON-005 — HTML graphics

: The HTML publication shall contain local SVG copies of all referenced Lucide icons and use local relative asset references that resolve from nested pages.

^ICON-006 — PDF graphics

: The PDF publication shall embed referenced icons as vector graphics. The LaTeX build shall contain local SVG copies and the converted PDF assets required for compilation.

^ICON-007 — Licensing

: The extension shall preserve and distribute applicable upstream copyright and licensing notices with the acquired and published icon assets.

^ICON-008 — Offline builds

: Once the pinned dependencies and tools have been provisioned, the icon extension shall perform documentation builds without network access. Missing or invalid cached inputs shall produce an actionable diagnostic rather than silently fetching an unpinned resource or rendering an incorrect icon.

## Integration

^ICON-012 — Independent component

: The extension shall integrate with the parent documentation build without adding an icon-specific dependency to the Tracey runtime or bundling the icon library in the Tracey wheel. Icon rendering shall preserve authored engineering item identities, references, relationships and native navigation; icon names and generated graphics shall not introduce semantic items or relationships.
