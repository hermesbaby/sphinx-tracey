# Test specification

`test_icons.py` in the extension directory contains the executable tests for these scenarios. They use independent fixtures in addition to the live parent-binder dogfood example.

## ^ICON-TST-001 — Provider and role

Verifies ICON-001, ICON-002, ICON-009 and ICON-011.

Provision the pinned distribution; enumerate canonical names and resolve each through the provider. Compare the inventory with the pinned upstream distribution. Parse representative names in MyST and reStructuredText without per-icon settings. Exercise unknown names, malformed/path-like names and invalid styling options; assert source-located diagnostics and failure under strict Sphinx settings. Build the catalog and compare its entries with the provider inventory. Verify the version and recorded archive digest and absence of vendored SVG copies from the extension source.

## ^ICON-TST-002 — On-demand and offline HTML

Verifies ICON-003, ICON-004, ICON-005, ICON-007 and ICON-008.

From a provisioned dependency cache, disconnect network access and build a nested HTML fixture containing repeated icons, multiple names and optional styles. Inspect the emitted HTML and actual rendered page with network requests blocked. Every referenced SVG resolves locally, its license notices are included, and there are no missing resources or rendering-related external requests. Only used icon assets are emitted in a clean non-catalog build; repeated identical renderings reuse one artifact. Modify one reference and compare a rebuilt result with a fresh build. Repeat with a missing or invalid dependency cache; the build gives an actionable diagnostic without an implicit download.

## ^ICON-TST-003 — Actual vector PDF

Verifies ICON-003, ICON-004, ICON-006, ICON-007, ICON-008 and ICON-010.

Build the same representative fixture with the existing pdfLaTeX/TinyTeX pipeline and network access disabled after provisioning. Verify the local copied SVGs, generated vector PDF assets and license notices in the LaTeX output. Open the compiled PDF independently of its build directory; inspect actual graphics, usable size, baseline alignment, repeated occurrences, styles, headings, lists, table cells and admonitions. Inspect the PDF to establish vector embedding rather than raster substitution. Verify native heading links and plain-text bookmarks. The PDF has no missing resources, external rendering dependency or new layout defects.

## ^ICON-TST-004 — Tracey coexistence and dogfooding

Verifies ICON-010, ICON-012 and the integration aspects of ICON-004.

Build a fixture containing headings with engineering identifiers, typed relationships, references, tables and plain text with and without decorative icon roles. Compare definitions, semantic relationships, reference ownership, diagnostics and native destinations; only intentional source-coordinate and presentation differences are allowed. The icon names, the catalog and generated assets add no engineering items or edges. Confirm the documented limit that an icon directly before a relationship phrase leaves a generic reference. Verify a meaningful live icon invocation in the parent binder through strict HTML and actual compiled PDF builds. Check that the component specification remains separate from the parent semantic inventory and release coverage, and that the Tracey wheel and runtime dependencies do not acquire icon assets or icon-specific dependencies.
