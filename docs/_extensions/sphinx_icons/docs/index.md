# sphinx-icons — specification binder

**DR;TL:** A local Sphinx extension renders named Lucide icons in documentation without changing the project's semantic content. Publications contain the required local rendering assets and remain readable offline.

## Intended use and scope

Documentation authors use the original Lucide icon names through a MyST or reStructuredText role. The extension supports the existing Tracey HTML and pdfLaTeX publication pipeline without requiring changes to the Tracey runtime. The complete pinned Lucide library is available to authors; only referenced icons are included in a normal build.

The extension is maintained initially in `docs/_extensions/sphinx_icons/` within the Tracey repository. Its own specification is separate from the Tracey product specification and release acceptance baseline. The [Engineering Handbook](https://hermesbaby.github.io/engineering-handbook/) and the parent repository's contributor instructions apply proportionately.

The initial scope excludes Unicode-to-icon mappings, icon fonts, online rendering dependencies, changes to the Tracey runtime and independent packaging or publication. Additional icon providers are not needed for this increment.

## Reading order

- [Requirements](01-requirements.md): normative behavior and constraints.
- [Design and authoring interface](02-design.md): local extension architecture, role syntax, resource lifecycle and decisions.
- [Test specification](03-test-specification.md): planned verification scenarios and acceptance criteria.

## Status

Initial specification, 2026-12-30. No extension implementation or verification is claimed. The next increment establishes a pinned upstream dependency, verifies feasibility with the current Sphinx and PDF toolchain, implements the agreed role with independent fixtures, and dogfoods it in the parent binder. The larger binder refactoring is a separate subsequent increment.

The item identifiers in this binder are component-specific and distinct from the parent Tracey release items. This directory is not part of the parent publication or its Tracey semantic inventory; the binder can acquire its own Sphinx publication in a later increment if useful.
