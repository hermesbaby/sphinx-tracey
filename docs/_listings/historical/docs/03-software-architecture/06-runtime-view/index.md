# Runtime view

![Read, resolve, render and export](_figures/runtime-build.svg)

Read/parse changed docs; purge stale contributions; merge parallel results; validate complete registry; resolve pending references and typed edges; invalidate dependent docs/views; generate native nodes; render; export. Candidate Sphinx hooks: config-inited/builder-inited, transforms, doctree-read, env-purge-doc, env-merge-info, env-updated, post-transforms, build-finished. Priorities and lifecycle guarantees require experiments. Live allocation happens before parsing via pre-build CLI.
