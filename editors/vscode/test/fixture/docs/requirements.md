# Requirements

## Alarm on pressure loss ^REQ-001

The ventilator shall raise an alarm within 200 ms. It builds on REQ-002.

Controls risk RSK-001.

^REQ-002 The ventilator shall measure the airway pressure.

^REQ-003
: The operator shall confirm every alarm. Derives from REQ-001.

```{include} shared/risks.inc
```

A typo such as REQ-0001 or REQ-009 is reported, `REQ-009` in code is not.

| ID                | Represents |
| :---------------- | :--------- |
| ^STK:Nurse        | REQ-001    |
| ^STK-Technician   | REQ-002    |
| ^STK:Ward:Manager | REQ-003    |

Names such as STK:Patient remain prose.
