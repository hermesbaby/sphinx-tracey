# Architecture

```{uml} diagrams/context.puml
:caption: ^FIG-001 Context
```

```{mermaid}
flowchart LR
  a["Pressure sensor REQ-002"] -->|IF-001| b[Alarm unit REQ-001]
```

:::{figure} diagrams/panel.svg

^FIG-002 Operator panel
:::

![Editable](diagrams/logic.drawio.svg)

```{figure} diagrams/flow.drawio

^FIG-003 Alarm flow
```

^IF-001 Pressure signal between sensor and alarm unit.

```{eval-rst}
^CMP-001 Alarm unit in *reStructuredText*. Satisfies REQ-001.
```
