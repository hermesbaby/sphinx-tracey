# Software design

**DR;TL:** The design uses a format-independent semantic core with source-format adapters, an exact identity registry and directed relationship model, a deterministic allocator, and a Git snapshot adapter. It reuses Sphinx's native nodes, collectors and builders. Similarity serves a strictly diagnostic purpose.

Status: active design with implemented core mechanisms, accepted future architectural directions and remaining feasibility gates. Normative behavior is in the [requirements](../02-software-requirements.md); implementation and test evidence are tracked in the [continuation](../../05-development-and-maintenance/08-evidence-ledger/index.md).

- [Software architecture](01-architecture.md)
- [Architecture and design decision records](02-design-decisions.md)
- [Public interfaces and internal organization](03-public-interfaces.md)
- [Software detailed design](04-detailed-design.md)
- [Infrastructure and release engineering](05-infrastructure-and-release.md)
- [Risks and technical gates](06-risks-and-gates.md)

~~~{toctree}
:hidden:

01-architecture
02-design-decisions
03-public-interfaces
04-detailed-design
05-infrastructure-and-release
06-risks-and-gates
~~~
