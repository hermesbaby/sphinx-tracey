# Identifier allocation

The author need not find a free number. Both `!REQ-CAMERA!` and `!REQ-CAMERA-!` request allocation. A pre-build command scans the complete effective source corpus, reserves already defined and referenced numeric slots, validates the plan, and replaces only pending definition tokens.

![Deterministic allocation flow](_figures/identifier-allocation.svg)

Sequential allocation (highest occupied + 1) is default; first-free is optional. Historical identities are retained by moving their definitions into a retirement chapter, not by using a Tracey-specific registry. Suggestions do not reserve numbers across Git branches.

Allocation is an explicit authoring operation. Ordinary builds must remain read-only. Source snapshots, project locking, atomic per-file replacement and idempotence reduce races; unsaved editor buffers cannot be detected reliably.
