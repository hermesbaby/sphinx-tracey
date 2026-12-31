# sphinx-icons — specification binder

**DR;TL:** A local Sphinx extension renders named Lucide icons in documentation without changing the project's semantic content. Publications contain the required local rendering assets and remain readable offline.

## Intended use and scope

Documentation authors use the original Lucide icon names through a MyST or reStructuredText role. The extension supports the existing Tracey HTML and pdfLaTeX publication pipeline without requiring changes to the Tracey runtime. The complete pinned Lucide library is available to authors; only referenced icons are included in a normal build.

The extension is maintained initially in `docs/_extensions/sphinx_icons/` within the Tracey repository. Its own specification is separate from the Tracey product specification and release acceptance baseline. The [Engineering Handbook](https://hermesbaby.github.io/engineering-handbook/) and the parent repository's contributor instructions apply proportionately.

The initial scope excludes Unicode-to-icon mappings, icon fonts, online rendering dependencies, changes to the Tracey runtime and independent packaging or publication. Additional icon providers are not needed for this increment.

## Reading order

- [Requirements](01-requirements.md): normative behavior and constraints.
- [Design and authoring interface](02-design.md): local extension architecture, role syntax, resource lifecycle and decisions.
- [Test specification](03-test-specification.md): verification scenarios and acceptance criteria.

## Component boundary

The item identifiers in this binder are component-specific and distinct from the parent Tracey release items. This directory is not part of the parent publication or its Tracey semantic inventory.
