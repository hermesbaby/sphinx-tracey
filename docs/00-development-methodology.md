# Development methodology

**DR;TL:** Develop specification-driven, test-driven increments. Elicit requirements, elaborate design (including optional risk-driven feasibility experiments), specify tests and user-facing behavior, implement in small TDD cycles, verify and integrate. Correct defects at their source and keep the specification binder consistent. Apply the same methodology to human and AI contributors.

## Development workflow

The preferred progression applies to each coherent development increment, not to the whole product as a one-pass waterfall. Solid arrows show the preferred progression. Dashed arrows show representative feedback paths when discoveries or failures require revisiting an earlier activity.

```{figure} _figures/development-workflow.drawio.svg
:alt: Development workflow showing seven stages, an optional feasibility experiment during design, and eight dashed feedback paths.
:width: 95%

Development workflow and feedback paths.
```

The following activities apply proportionately to the scope and risk of the change. Assess the impact on every relevant artifact; do not make gratuitous document changes.

| Activity                    | Expected outcome                                                                                                         |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| 1. Requirements engineering | Elicit, analyze, refine, agree and specify requirements and acceptance criteria; record the impact on existing ones.     |
| 2. Software design          | Evaluate architectural consequences; apply SOLID principles and appropriate patterns; resolve significant uncertainties. |
| 3. Test specification       | Specify positive, negative, boundary and regression scenarios with objective expected outcomes and requirement traces.   |
| 4. User guide               | Describe intended user-facing behavior, usage, limitations and examples before implementing it.                          |
| 5. Implementation           | Evolve executable test code and production code using TDD, the Transformation Priority Premise and refactoring.          |
| 6. Verification             | Run applicable tests and quality checks; inspect results and actual outputs; reconcile specifications and evidence.      |
| 7. Commit and integrate     | Record coherent increments, keep the default branch buildable and integrate verified changes under the Git workflow.     |

Relevant artifacts: [requirements](02-software-requirements.md), [design](03-software-design.md), [test specification](04-software-test-specification.md), [user guide](01-user-guide.md), [technical feasibility](05-feasibility/index.md) and [continuation](06-continuation.md).

### Feedback paths

| Path | Discovery                        | Return to                |
| ---- | -------------------------------- | ------------------------ |
| F1   | Hypothesis not confirmed         | Software design          |
| F2   | Requirement conflict             | Requirements engineering |
| F3   | Untestable requirement           | Requirements engineering |
| F4   | Usability issue                  | Requirements engineering |
| F5   | Architectural/design deficiency  | Software design          |
| F6   | Missing verification scenario    | Test specification       |
| F7   | Implementation defect            | Implementation           |
| F8   | Test specification defect        | Test specification       |

Correct a defect at the level where it originated, not merely where it was discovered. For instance, a failing test that exposes an incorrect requirement returns to requirements engineering via the test specification; it must not be made green by hiding the inconsistency. Revisit all downstream affected artifacts. Obtain product-owner agreement for altered observable behavior, normative contradictions or scope changes; engineering choices within approved requirements can be resolved by the implementer.

## Feasibility experiments

Feasibility experiments are optional, risk-driven activities within software design. Resolve significant technical uncertainties with targeted experiments before committing to the affected production implementation. An experiment records its motivation, hypothesis, objective acceptance criteria, minimal isolated prototype, reproducible results, conclusion (confirmed, rejected or partial), limitations and implications for the design.

Record experiments and evidence in [technical feasibility](05-feasibility/index.md), including exact dependency versions, platform, input fixtures, commands and observed outputs. A failed or partial experiment informs a design revision or further investigation. Do not mark the gate complete if a critical uncertainty remains. An experiment is not production acceptance evidence; its code is disposable by default and any production reuse must meet the same implementation and verification requirements as other code.

## Engineering principles and test-driven implementation

- Apply SOLID principles, separation of concerns and suitable design patterns where they improve the design. Keep the semantic core independent of source adapters, rendering and infrastructure.
- Prefer simplicity (KISS), avoid duplication of knowledge (DRY), and avoid speculative features and abstractions (YAGNI).
- Record significant architectural choices and their rationale in ADRs; update the detailed design when evidence changes a decision.
- For new or corrected behavior, write a focused executable test first, observe it fail for the intended reason (red), implement the smallest appropriate change that makes it pass (green), and refactor without changing verified behavior.
- Use Robert C. Martin's [Transformation Priority Premise](https://blog.cleancoder.com/uncle-bob/2013/05/27/TheTransformationPriorityPremise.html) to guide the choice of successive tests and small behavior-changing transformations. Prefer gradual generalization over prematurely complex implementations.
- For behavior-preserving refactoring, establish passing regression coverage before changing structure. Keep test code maintainable and independent of implementation details where possible.
- Link applicable tests to the requirements and test scenarios they verify. A declared trace is not proof of execution or success.
- Check actual Sphinx HTML and compiled PDF destinations where relevant, not just successful compilation; use independent fixtures alongside dogfooding.

## Definition of done

For each development increment, assess and update the impacted artifacts before integration:

- [ ] Affected requirements are specified and agreed, and acceptance criteria are clear.
- [ ] Software design and relevant ADRs are current; significant technical uncertainties affecting this increment are resolved.
- [ ] Test specification includes applicable positive, negative, boundary and regression scenarios.
- [ ] User guide reflects the intended and implemented user-facing behavior.
- [ ] Production code and test code conform to the design and satisfy the applicable test scenarios.
- [ ] Requirement-to-test traceability is current and passing evidence is recorded.
- [ ] Applicable linting, formatting, tests, documentation builds and CI checks pass.
- [ ] Continuation checklist reflects actual status, remaining limitations and evidence.
- [ ] Changes are coherently committed and follow the approved Git workflow.

This checklist is an impact-based gate, not a requirement to modify unaffected files. Record justified exceptions and partial progress honestly; do not represent incomplete experimentation as verified production behavior.

## Integration, quality and release

During initial implementation, make small coherent commits for minor steps and use feature branches for major increments. Integrate directly into main after applicable checks pass, without pull requests. After acceptance of the first production-grade version, use the pull-request workflow. The repository's `CONTRIBUTING.md` provides commands, Markdown and Python source conventions, lint/format rules and the policy for narrow exclusions; the [software design](03-software-design.md) specifies infrastructure, ChronVer and release gates.

The methodology applies equally to human and AI contributors. Neither may bypass requirements, design or verification merely because implementation is easy to generate.
