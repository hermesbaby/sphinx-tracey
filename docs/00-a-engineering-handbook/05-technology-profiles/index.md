# Technology profiles

Describe a reusable technical context, applicability, rationale, mechanisms, limitations and verification — not a universal obligation to select the technology.

## Bash and command-level tests

[Bats](https://bats-core.readthedocs.io/) is one candidate for shell-level executable contract tests. Evaluate real gaps in script arguments, exit status, environment, filesystem effects and installation workflows. A Python-native CLI may already have independent subprocess tests with fewer dependencies and better native-platform coverage. Bash tests alone do not prove Windows-native behavior; pure Python internals usually belong in unit and integration tests. Compare maintenance cost, portability, test oracle independence and CI setup. Select a focused test of a real gap rather than a second framework solely for consistency. Record applicability and rationale in the project tailoring.

## Docs-as-code with Sphinx and MyST

Maintain a version-controlled, human-readable source tree, native document links, editable figures and independently checked outputs. Use native source and output conventions where possible. Pin applicable dependencies, document the build commands and supported formats, and verify strict builds and actual rendered content. Prefer adaptive layout based on measured page geometry and content rather than per-figure percentages; explicit sizes can be preferred dimensions subject to safe fitting. Inspect page margins, readability, captions, table wrapping, numbering, links and actual graphical output. Keep generated files out of the authored source tree. Exact layout thresholds, brand assets, commands, supported builders, and checker obligations are determined in project tailoring.
