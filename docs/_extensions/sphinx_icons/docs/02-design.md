# Design and authoring interface

This chapter describes the intended design, not an implemented interface.

## Authoring

The role accepts a canonical kebab-case name from the selected Lucide release. For ordinary usage, no styling parameters are needed.

~~~markdown
## {icon}`compass` Product overview

The {icon}`search` search function locates items.

- {icon}`circle-check` Accepted
~~~

The equivalent reStructuredText inline role is shown below.

~~~rst
:icon:`compass`
~~~

An optional semicolon-delimited list of key-value options supports styling:

~~~markdown
{icon}`shield-check; style=success`
{icon}`database; size=2em`
{icon}`settings; stroke-width=1`
~~~

The initial catalog interface is a directive named `icon-catalog`.

~~~markdown
:::{icon-catalog}
:::
~~~

These are literal planned examples, not live invocations. Once implemented, independent fixtures and a live parent-binder example demonstrate the actual syntax and output.

## Local component and asset lifecycle ^ICON-ADR-001

The extension lives under the parent documentation source directory in `_extensions/sphinx_icons/`. Sphinx loads it from that directory through the parent configuration. The extension's logical dependency is on Sphinx and its icon provider, not on Tracey.

The provider uses the official Lucide static SVG distribution (see [Lucide static assets](https://lucide.dev/guide/static)). Dependency provisioning acquires a pinned release into a local dependency or cache directory outside the extension source. Its version, digest and applicable license notices are recorded together. The exact release and provisioning command will be selected and verified during implementation. A build does not download assets implicitly. The source repository contains the pin and extension code, not duplicate upstream icon files.

The resolver validates names against the available icon catalog. It never interprets a name as an arbitrary filesystem path or URL. It resolves used icons to native inline presentation nodes. HTML copies the referenced SVGs into the publication and emits local image references; the LaTeX builder copies the referenced SVGs and converts them to vector PDF graphics using the established local SVG-to-PDF tooling. The compiled PDF embeds the graphics.

Identical icon and rendering inputs share a generated artifact, with the cache key including the upstream revision, content and relevant rendering options. Generated outputs, including licenses, are managed as build products. Changes to dependencies or options invalidate affected artifacts. Unreferenced assets are not copied in a clean normal build.

This design addresses ICON-001, ICON-002, ICON-003, ICON-004, ICON-005, ICON-006, ICON-007, ICON-008 and ICON-012.

## Presentation boundary ^ICON-ADR-002

The role is explicit rather than using automatic Unicode replacement. A shared semantic icon node supports builder-specific rendering and a plain-text fallback policy for decorative icons. Native headings, anchors, bookmarks and Tracey extraction retain the authored visible words and engineering semantics. Decorative graphics do not stand in for status labels or other essential information.

The default style follows the surrounding font size and color as supported by each builder. Optional named styles provide reusable semantic colors; invalid or unsafe options are rejected. The exact option parser, Sphinx event order, image sizing and bookmark behavior require a feasibility experiment with the existing locked toolchain. The parent Sphinx build excludes the component's own binder from source discovery; it remains a separately maintained specification.

This design addresses ICON-009, ICON-010, ICON-011 and ICON-012. A separate installable package, Unicode shortcuts and alternative providers are deferred rather than prerequisites.
