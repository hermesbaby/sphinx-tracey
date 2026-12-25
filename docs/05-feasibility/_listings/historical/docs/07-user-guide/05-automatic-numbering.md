# Automatic numbering

```markdown
!REQ-CAMERA! New requirement.
!REQ-CAMERA-! Another requirement.
```

```bash
uv run sphinx-tracey allocate docs --dry-run
uv run sphinx-tracey allocate docs
uv run sphinx-autobuild docs _build/html --pre-build "sphinx-tracey allocate docs"
```

Both delimiters remain mandatory, including for pending requests. Missing delimiters or internal whitespace are diagnostics, not allocation requests. Allocator changes only valid pending tokens in saved sources, and aborts on malformed definition warnings. Existing IDs and unresolved referenced slots are occupied; manual retirement retains definitions in a dedicated chapter. Suggestions are not cross-branch reservations. Avoid conflicts with unsaved editor buffers.
