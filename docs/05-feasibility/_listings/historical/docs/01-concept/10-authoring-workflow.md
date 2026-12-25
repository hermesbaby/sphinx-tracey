# Live authoring workflow

```bash
uv run sphinx-autobuild docs _build/html --pre-build "sphinx-tracey allocate docs"
```

The allocator runs before the Sphinx document-reading phase. The editor sees an external change; the browser reloads the rendered result. A second watcher event may trigger a redundant rebuild, but the allocator must converge without writing unchanged files.

![Author save, allocation and live rebuild](_figures/live-authoring-sequence.svg)

A direct opt-in Sphinx integration is an alternative; the CLI and extension share the same allocation core. CI checks rather than modifies source files. A pre-commit validation hook and editor tasks can supplement the workflow; LSP is deferred.
