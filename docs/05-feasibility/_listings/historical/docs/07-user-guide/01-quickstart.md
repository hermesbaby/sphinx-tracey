# Quickstart

```bash
uv add sphinx-tracey
```

```python
from sphinx_tracey import numbered_type
extensions = ["myst_parser", "sphinx_tracey"]
tracey_types = {"requirement": numbered_type("REQ"),
                "testcase": numbered_type("TC")}
```

```markdown
## !REQ-001! Camera synchronization

All cameras shall synchronize.

## !TC-001! Synchronization test

See REQ-001.
```

Configure typed vocabulary to turn controlled declarations into formal edges. Build with sphinx-build; use sphinx-autobuild pre-build allocation for live editing.
