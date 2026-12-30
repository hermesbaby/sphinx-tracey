# Configuration

Configuration is validated before source modifications. Intended minimal interface:

```python
from sphinx_tracey import numbered_type

extensions = ["myst_parser", "sphinx_tracey"]
tracey_types = {
    "requirement": numbered_type("REQ"),
    "decision": numbered_type("ADR"),
    "specification": numbered_type("SPEC"),
    "testcase": numbered_type("TC"),
    "constraint": numbered_type("CON"),
    "component": {"pattern": r"COMP-[A-Z0-9-]+"},
}
```

| Setting | Default |
|---|---|
| tracey_types | {} |
| tracey_relationship_types | {} |
| tracey_relationship_languages | Explicit selection; no dependency on output language |
| tracey_relationship_conjunctions | ["and"] plus enabled packs/custom additive words |
| tracey_allow_arbitrary_conjunction | False |
| tracey_definition_format | "[{id}]" |
| tracey_reference_format | "{id}" |
| tracey_allocate_on_build | False |
| tracey_native_labels | True |
| tracey_collect_native_references | True |
| tracey_export | True |
| tracey_export_filename | "tracey.json" |
| tracey_constraints | [] |

`numbered_type("REQ", scope="type", strategy="sequential", digits=3, start=1)` defines the default number policy. Advanced type entries supply complete pattern, optional allocation pattern, number and qualifier named groups, numbering_scope, numbering_strategy, number_start, number_min_digits, allocation_template. Full-match complete and allocation patterns must be disjoint for encountered candidates; reject ambiguity across types. Regex is not a generator: custom allocation requires a valid construction template or equivalent helper. Validate generated IDs; report exhausted/unrepresentable candidates.

Identity is case-insensitive ASCII; original spelling preserved. Default numbered qualifier segments contain at least one ASCII letter. Case handling of custom regexes is part of their explicit configuration; the registry canonicalizes recognized IDs. Formatting accepts id, type, qualifier, number; absent optional values are empty. No formatting option changes semantics. Definition delimiters and bare reference syntax are fixed, not configurable. Choose distinctive patterns: every complete bare match in eligible text is a reference even if no corresponding definition exists. Ordinary text matching a pattern must be protected (e.g. inline code) if intended literally.

Relationship configuration:

```python
tracey_relationship_types = {
    "verifies": {
        "allowed_pairs": [("testcase", "requirement"), ("testcase", "specification")],
        "vocabulary": {
            "en": {"forward": ["verify", "verifies"],
                   "inverse": ["verified by", "is verified by"],
                   "neutral": ["verification"]},
            "de": {"forward": ["verifiziert"],
                   "inverse": ["wird verifiziert durch"],
                   "neutral": ["Verifikation"]},
        },
    },
    "see": {"allowed_pairs": None, "vocabulary": {
        "en": {"forward": ["see", "see also"]},
        "de": {"forward": ["siehe", "siehe auch"]},
    }},
}
tracey_relationship_languages = ["en", "de"]
tracey_constraints = [{"type": "requirement", "relationship": "verifies",
                       "direction": "incoming", "related_type": "testcase",
                       "min_count": 1, "severity": "warning"}]
```

These names are intended APIs; precise Python helper signatures and pack merge mechanics are detailed-design work. Empty allowed_pairs permits no edges; None imposes no type restriction. Unknown type names and ambiguous vocabulary are configuration errors. Built-in language packs provide reusable phrases, not mandatory project-specific type signatures.
