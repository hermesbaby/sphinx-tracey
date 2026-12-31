# Design and authoring interface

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

An optional semicolon-delimited list of key-value options supports styling.

~~~markdown
{icon}`shield-check; style=success`
{icon}`database; size=2em`
{icon}`settings; stroke-width=1`
~~~

| Option         | Value                                       | Default |
| :------------- | :------------------------------------------ | :------ |
| `size`         | 0.5em to 8em, relative to the text          | 1em     |
| `color`        | Hexadecimal color, such as `#1565c0`        | Black   |
| `stroke-width` | 0.5 to 4, in units of the 24-unit icon grid | 2       |
| `style`        | Name of a style                             | None    |

The built-in styles `success`, `warning`, `danger`, `info` and `muted` set a color. The configuration value `icons_styles` adds or replaces styles, for example `{"brand": {"color": "#cf6b3b"}}`. An explicit option has priority over the same option of the style.

Only canonical names are valid. The diagnostic for an upstream alias contains the canonical name. An unknown name, an invalid option and an unusable distribution cause the warnings `icons.unknown_icon`, `icons.invalid_option` and `icons.provider`.

The directive `icon-catalog` lists all icons with their names.

~~~markdown
:::{icon-catalog}
:::
~~~

The catalog adds more than 2,000 graphics to the publication. It is intended for a separate HTML build, not for the parent binder.

With Tracey, do not place an icon directly before a relationship phrase or in a typed table column. Tracey accepts only complete declarations there, so any inline markup leaves a generic reference or an invalid cell.

## Local component and asset lifecycle ^ICON-ADR-001

The extension lives under the parent documentation source directory in `_extensions/sphinx_icons/`. Sphinx loads it from that directory through the parent configuration. The extension's logical dependency is on Sphinx and its icon provider, not on Tracey.

The provider uses the official Lucide static SVG distribution (see [Lucide static assets](https://lucide.dev/guide/static)). `lucide.json` records its version, address, digest and license. The command `python docs/_extensions/sphinx_icons/provider.py` downloads this release, compares the digest and stores the unchanged archive in `.cache/sphinx-icons`, outside the extension source and ignored by Git. The configuration value `icons_cache` selects another directory. A build verifies the digest again and reads the icons from the archive; it does not download assets. The source repository contains the pin and extension code, not duplicate upstream icon files.

The resolver validates names against the available icon catalog. It never interprets a name as an arbitrary filesystem path or URL. The role creates an inline node without text. After reading, a transformation generates the graphics of the used icons and passes them to the image handling of Sphinx, which copies them into the publication. HTML refers to the local SVG files. For LaTeX, one Inkscape process converts all new SVG files of the document to vector PDF graphics, which the compiled PDF embeds.

Identical icon and rendering inputs share a generated artifact, whose file name contains a digest of the upstream revision, content and relevant rendering options. Generated outputs, including licenses, are managed as build products. Changes to dependencies or options invalidate affected artifacts. Unreferenced assets are not copied in a clean normal build.

This design addresses ICON-001, ICON-002, ICON-003, ICON-004, ICON-005, ICON-006, ICON-007, ICON-008 and ICON-012.

## Presentation boundary ^ICON-ADR-002

The role is explicit rather than using automatic Unicode replacement. A shared semantic icon node supports builder-specific rendering and a plain-text fallback policy for decorative icons. Native headings, anchors, bookmarks and Tracey extraction retain the authored visible words and engineering semantics. Decorative graphics do not stand in for status labels or other essential information.

The size and the baseline follow the surrounding text. The color does not: an SVG image in HTML cannot inherit it, and a CSS mask, which could, is blocked when a reader opens the local files directly. Both builders therefore use black unless an option or a style sets another color. Optional named styles provide reusable semantic colors; invalid or unsafe options are rejected.

The extension moves the space between an icon and the words of a heading to the icon and omits icons from the navigation. Page titles, tables of contents and PDF bookmarks therefore contain exactly the visible words. Builders without graphics omit the icons. The parent Sphinx build excludes the component's own binder from source discovery; it remains a separately maintained specification.

This design addresses ICON-009, ICON-010, ICON-011 and ICON-012. A separate installable package, Unicode shortcuts and alternative providers are outside this design.
