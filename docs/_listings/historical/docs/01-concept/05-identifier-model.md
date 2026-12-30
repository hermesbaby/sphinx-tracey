# Identifier model

The complete identifier is stable and case-insensitively unique project-wide. Preserve definition spelling for display. Numbered types may have optional qualifier segments; non-numbered types are equally valid.

![Type prefix, qualifier and number](_figures/identifier-structure.svg)

Examples: `REQ-001`, `REQ-CAMERA-042`, `REQ-SW-API-003`, `COMP-CAMERA-MANAGER`. Default qualifier segments contain at least one ASCII letter; numeric-only segments are not allowed in qualifiers. Custom patterns may vary if unambiguous. Number space is distinct from identity namespace and content scope. The default is per type; per type and qualifier is configurable. See [configuration](../02-system-requirements/03-configuration.md).
