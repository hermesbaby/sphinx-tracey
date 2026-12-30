# Domain-specific vocabulary examples

Tracey remains domain-independent. The optional declarative relationship vocabulary introduced by WP-14 (ADR-020, REQ-064) allows projects to tailor the language of typed claims without changing the engine. This chapter is informative; its examples are not official standard vocabularies or evidence of regulatory conformity.

## Composition and usage

The maintained, copyable YAML files live in [`examples/vocabularies/`](https://github.com/hermesbaby/sphinx-tracey/tree/main/examples/vocabularies) in the source distribution and repository. Select the relevant files in `conf.py` after copying them alongside the project's documentation. The built-in vocabulary remains enabled unless explicitly disabled. No example is selected automatically.

~~~python
tracey_vocabulary = {
    "files": [
        "vocabularies/systems-engineering.yaml",
        "vocabularies/software-engineering.yaml",
        "vocabularies/risk-management.yaml",
        "vocabularies/medical-device.yaml",
        "vocabularies/cybersecurity.yaml",
        "vocabularies/quality-management.yaml",
    ],
}
~~~

For an automotive project, select the systems, software, risk, Automotive SPICE, functional safety, cybersecurity and quality modules, omitting the medical module. A project may also start from scratch with `"builtin": False`, retaining generic references and identity discovery.

Each module owns distinct canonical relationship keys so all supplied examples can be combined. Some keys extend the built-in vocabulary by adding directed family restrictions: for example, the software module restricts `verifies` to `TST` → `SWR`. Such restrictions affect **every** claim of that type in the effective vocabulary, including built-in aliases. Adapt or remove these deliberately if the project uses other allowed pairs. Independent resources cannot silently override or union different explicit restrictions for the same key; consolidate the allowed pairs into one definition when tailoring. Selecting only a domain module does not declare or require other families.

## Reading the UML models

Each class represents an illustrative identifier family, not a software class or an individual item. An arrow points from canonical source to canonical target and its label is the canonical relationship key. An inverse phrase expresses the same oriented edge. Neither the class diagram nor its YAML creates item identities, occurrences or edges. Families are discovered from actual definitions in documents; the YAML only restricts allowed endpoint families. No multiplicity or mandatory link is implied. The models intentionally show small subsets rather than reproducing the standards' full semantics.

For instance, using the medical-device resource, the following Markdown declares two items and an explicit typed relationship:

~~~markdown
^RCM-001 Measurement plausibility control.

^SWR-001 Detect implausible measurements.

SWR-001 realizes risk control RCM-001.

RCM-001 is realized by requirement SWR-001.
~~~

Both declarations represent one canonical `realizes-control` edge from `SWR-001` to `RCM-001`, retaining both authored occurrences. The diagram does not create that edge.

~~~{raw} latex
\clearpage
~~~

## Systems Engineering — ISO/IEC/IEEE 15288 and 29148

Copy {download}`systems-engineering.yaml <../../../examples/vocabularies/systems-engineering.yaml>` and tailor the family names and claims to the project.

~~~{uml}
:caption: Illustrative allowed canonical relationships.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "NEED\nStakeholder need" as need
class "STR\nStakeholder requirement" as str
class "SYS\nSystem requirement" as sys
class "ARC\nArchitecture element" as arc
class "VAL\nValidation case" as val
str --> need : refines
sys --> str : derives-from
sys --> arc : allocated-to
val --> need : validates
@enduml
~~~

~~~{raw} latex
\clearpage
~~~

~~~{literalinclude} ../../../examples/vocabularies/systems-engineering.yaml
:language: yaml
:caption: systems-engineering.yaml
~~~

~~~{raw} latex
\clearpage
~~~

## Software Engineering — ISO/IEC/IEEE 12207

Copy {download}`software-engineering.yaml <../../../examples/vocabularies/software-engineering.yaml>` and tailor the family names and claims to the project.

~~~{uml}
:caption: Illustrative allowed canonical relationships.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "SYS\nSystem requirement" as sys
class "SWR\nSoftware requirement" as swr
class "SWD\nSoftware design element" as swd
class "TST\nTest case" as tst
swr --> sys : traces-to-system
swd --> swr : implements
tst --> swr : verifies
@enduml
~~~

~~~{raw} latex
\clearpage
~~~

~~~{literalinclude} ../../../examples/vocabularies/software-engineering.yaml
:language: yaml
:caption: software-engineering.yaml
~~~

~~~{raw} latex
\clearpage
~~~

## Risk management — ISO 14971 and general product safety

Copy {download}`risk-management.yaml <../../../examples/vocabularies/risk-management.yaml>` and tailor the family names and claims to the project.

~~~{uml}
:caption: Illustrative allowed canonical relationships.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "HAZ\nHazard" as haz
class "HS\nHazardous situation" as hs
class "HARM\nHarm" as harm
class "RISK\nRisk" as risk
class "RCM\nRisk control measure" as rcm
haz --> hs : leads-to
hs --> harm : can-cause
risk --> hs : assesses-risk-of
rcm --> risk : mitigates
@enduml
~~~

~~~{raw} latex
\clearpage
~~~

~~~{literalinclude} ../../../examples/vocabularies/risk-management.yaml
:language: yaml
:caption: risk-management.yaml
~~~

~~~{raw} latex
\clearpage
~~~

## Medical devices — MDR, IEC 62304 and IEC 62366-1

Copy {download}`medical-device.yaml <../../../examples/vocabularies/medical-device.yaml>` and tailor the family names and claims to the project.

~~~{uml}
:caption: Illustrative allowed canonical relationships.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "GSPR\nGeneral safety and performance requirement" as gspr
class "SWR\nSoftware requirement" as swr
class "RCM\nRisk control measure" as rcm
class "CLM\nClinical claim" as clm
class "EVD\nEvidence" as evd
swr --> gspr : addresses-gspr
swr --> rcm : realizes-control
evd --> clm : substantiates
@enduml
~~~

~~~{raw} latex
\clearpage
~~~

~~~{literalinclude} ../../../examples/vocabularies/medical-device.yaml
:language: yaml
:caption: medical-device.yaml
~~~

~~~{raw} latex
\clearpage
~~~

## Automotive SPICE — illustrative engineering work products

Copy {download}`automotive-spice.yaml <../../../examples/vocabularies/automotive-spice.yaml>` and tailor the family names and claims to the project.

~~~{uml}
:caption: Illustrative allowed canonical relationships.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "SYS\nSystem requirement" as sys
class "SWR\nSoftware requirement" as swr
class "SAR\nSystem architecture element" as sar
class "SVT\nSystem verification case" as svt
swr --> sys : refines-system
sar --> sys : satisfies-system
svt --> sys : verifies-system
@enduml
~~~

~~~{raw} latex
\clearpage
~~~

~~~{literalinclude} ../../../examples/vocabularies/automotive-spice.yaml
:language: yaml
:caption: automotive-spice.yaml
~~~

~~~{raw} latex
\clearpage
~~~

## Automotive functional safety — ISO 26262

Copy {download}`functional-safety.yaml <../../../examples/vocabularies/functional-safety.yaml>` and tailor the family names and claims to the project.

~~~{uml}
:caption: Illustrative allowed canonical relationships.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "HE\nHazardous event" as he
class "SG\nSafety goal" as sg
class "FSR\nFunctional safety requirement" as fsr
class "TSR\nTechnical safety requirement" as tsr
class "SSR\nSoftware safety requirement" as ssr
class "HSR\nHardware safety requirement" as hsr
sg --> he : addresses-event
fsr --> sg : refines-goal
tsr --> fsr : refines-fsr
ssr --> tsr : refines-tsr
hsr --> tsr : refines-tsr
@enduml
~~~

~~~{raw} latex
\clearpage
~~~

~~~{literalinclude} ../../../examples/vocabularies/functional-safety.yaml
:language: yaml
:caption: functional-safety.yaml
~~~

~~~{raw} latex
\clearpage
~~~

## Cybersecurity — ISO/IEC 27001, IEC 81001-5-1 and ISO/SAE 21434

Copy {download}`cybersecurity.yaml <../../../examples/vocabularies/cybersecurity.yaml>` and tailor the family names and claims to the project.

~~~{uml}
:caption: Illustrative allowed canonical relationships.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "AST\nAsset" as ast
class "THR\nThreat" as thr
class "VUL\nVulnerability" as vul
class "CTRL\nSecurity control" as ctrl
class "CRISK\nCybersecurity risk" as crisk
thr --> ast : threatens
thr --> vul : exploits
ctrl --> ast : protects
ctrl --> crisk : controls-cyber-risk
@enduml
~~~

~~~{raw} latex
\clearpage
~~~

~~~{literalinclude} ../../../examples/vocabularies/cybersecurity.yaml
:language: yaml
:caption: cybersecurity.yaml
~~~

~~~{raw} latex
\clearpage
~~~

## Quality management — ISO 13485, ISO 9001 and IATF 16949

Copy {download}`quality-management.yaml <../../../examples/vocabularies/quality-management.yaml>` and tailor the family names and claims to the project.

~~~{uml}
:caption: Illustrative allowed canonical relationships.

@startuml
hide empty members
skinparam monochrome true
skinparam shadowing false
class "NC\nNonconformity" as nc
class "CA\nCorrective action" as ca
class "QEV\nQuality evidence" as qev
ca --> nc : corrects
qev --> ca : evidences-action
@enduml
~~~

~~~{raw} latex
\clearpage
~~~

~~~{literalinclude} ../../../examples/vocabularies/quality-management.yaml
:language: yaml
:caption: quality-management.yaml
~~~

## Vocabulary versus a compliance profile

The vocabulary defines language: canonical types, aliases, direction and eligible endpoint pairs. A compliance-oriented profile defines expectations, such as a minimum direct verification coverage or required risk-control implementation evidence. A valid vocabulary does not require the presence of a relationship and cannot establish the effectiveness of a risk control, a passed test or compliance with a standard.

Use the existing explicit CLI checks and report parameters to examine such questions. A reusable declarative compliance-profile format is a possible future enhancement, not functionality introduced by WP-14. Keep the vocabulary and the acceptance rules independently reviewable; neither substitutes for product-specific applicability assessment or engineering evidence.

## References for tailoring

- [ISO/IEC/IEEE 15288](https://www.iso.org/standard/81702.html) and [ISO/IEC/IEEE 29148](https://www.iso.org/standard/72089.html).
- [ISO/IEC/IEEE 12207](https://www.iso.org/standard/90219.html).
- [EU MDR](https://eur-lex.europa.eu/eli/reg/2017/745/oj/eng), ISO 14971, ISO 13485, [IEC 62304](https://webstore.iec.ch/en/publication/22794) and [IEC 62366-1](https://webstore.iec.ch/en/publication/67220).
- [Automotive SPICE](https://vda-qmc.de/en/automotive-spice/automotive-spice-veroeffentlichungen/), [ISO 26262](https://www.iso.org/standard/68383.html) and IATF 16949.
- ISO/IEC 27001, [IEC 81001-5-1](https://www.iso.org/standard/76097.html) and [ISO/SAE 21434](https://www.iso.org/standard/70918.html).
