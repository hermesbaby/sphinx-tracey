# Motivation

Sphinx and MyST already resolve document labels, headings, figures, tables, equations and domain objects across files, including numbered references and Intersphinx inventories. Explicit MyST targets such as `(id)=`, attributes such as `{#id}` and links such as `[](#id)` are useful for navigation but ordinarily do not display identifiers at their definitions or establish the scope of engineering artifacts.

Engineering documents need stable identities for requirements, decisions, risks, constraints, assumptions, tests, interfaces and other arbitrary objects. A reader must see the identifier, follow references in HTML and PDF, and distinguish mere mentions from explicitly declared satisfaction or verification. Authors should not need to look up numbers or maintain a second database. Markdown and Git remain the authoritative sources.

Tracey bridges native cross-references and formal traceability without mandating requirements directives or an engineering methodology. It is not a replacement for Sphinx-Needs or MLX Traceability: its niche is low-overhead inline notation and structural scope.

![Product concept](_figures/product-concept.svg)
