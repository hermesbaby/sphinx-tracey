# Instructions for AI contributors

Apply the same engineering methodology and quality gates as human contributors.
Do not infer previously approved requirements from chat history or historical evidence.

## Mandatory reading order

1. [CONTRIBUTING.md](CONTRIBUTING.md) — local commands, source conventions, exclusions and Git workflow.
2. [Engineering philosophy](https://github.com/hermesbaby/engineering-handbook/blob/32a9840a88c8c8cc23193006372206c3aa469a7f/docs/01-philosophy.md) and [writing conventions](https://github.com/hermesbaby/engineering-handbook/blob/32a9840a88c8c8cc23193006372206c3aa469a7f/docs/04-conventions.md); [development methodology](https://github.com/hermesbaby/engineering-handbook/blob/32a9840a88c8c8cc23193006372206c3aa469a7f/docs/02-methodology.md) — Initial Assessment, Definition of Ready, workflow, feedback paths, TDD, feasibility and Definition of Done; [Tracey engineering tailoring](docs/05-development-and-maintenance/01-engineering-tailoring.md) — supplementary product obligations.
3. [Documentation index](docs/index.md) — current baseline; [open issues](https://github.com/hermesbaby/sphinx-tracey/issues) — outstanding work and findings. Closed issues contain the former development plan, review findings and evidence ledger; [issue 71](https://github.com/hermesbaby/sphinx-tracey/issues/71) lists them.
4. [User guide](docs/02-user-documentation/01-user-guide/index.md), [stakeholder requirements](docs/03-specification/01-stakeholder-requirements.md), [software requirements](docs/03-specification/02-software-requirements.md), [software design](docs/03-specification/03-software-design/index.md) and [test specification](docs/04-verification-and-assurance/02-test-specification.md) — intended behavior, normative details and verification.
5. [Technical feasibility](docs/04-verification-and-assurance/03-technical-feasibility/index.md) — relevant experiments, limits and open gates.

Read the relevant code, tests and configuration before making changes.
The requirements govern observable behavior; the design and ADRs govern agreed engineering decisions.
If normative sources conflict, do not silently choose a new behavior: obtain product-owner agreement.
Resolve ordinary engineering details within the approved requirements independently.

## Development and verification

Follow the methodology for each increment: assess and update the impacted specifications,
design and test scenarios; conduct risk-driven feasibility experiments when needed;
write failing executable tests before new or corrected behavior, implement in small TDD
cycles using the Transformation Priority Premise, and refactor without changing behavior.

For every new or materially changed Tracey directive, add a meaningful live
invocation to the binder in the same increment. Verify the actual supported
HTML/PDF output and specified behavior in other builders, in addition to
independent tests. A fenced syntax sample is not a dogfood invocation.

Keep requirement-to-test traceability current. Do not write progress into the binder: record it in issues and pull requests
as described in [progress and records](docs/05-development-and-maintenance/01-engineering-tailoring.md#progress-and-records).
Distinguish a passing test from a planned scenario, and partial feasibility from production acceptance.
Do not silently remove, weaken, skip or rewrite tests merely to make a check pass.

Write readable Markdown and Python conforming to the shared repository lint/format rules.
Run the applicable commands in CONTRIBUTING.md before integration.
Respect the documented exclusion policy; do not broaden ignore patterns to evade checks.
Never run experimental allocators on repository documentation. Preserve reference-only graphical
resources, historical evidence and original fixture bytes when intentionally preserved.

The project is in the maintenance phase. Make small coherent commits on a branch and integrate into main
through a pull request, with a merge commit, only after review and after the applicable checks pass.
Do not delete branches without authorization and checking commit reachability from main.
Follow the documented release gates;
do not tag or publish development artifacts without authorization.
