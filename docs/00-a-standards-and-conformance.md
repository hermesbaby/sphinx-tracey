# Standards and conformance

**DR;TL:** Tracey's own development follows an evidence-based, proportionate approach to software engineering standards. The project aims for demonstrable conformance to a deliberately selected and tailored profile, not external certification. This is separate from the standards that users apply to their products.

## Purpose and boundaries

Tracey is a general-purpose engineering documentation and traceability tool. Its development practices should offer a credible example of rigorous, lightweight software engineering with Git, docs-as-code and automated verification. The standards selection does not impose an engineering methodology on users or restrict the tool to a particular industry.

This document defines the intended adoption and assessment strategy. It is not a declaration of conformance, a completed normative assessment, or an expansion of the Release 1 functional scope. The published descriptions of the standards establish their relevance; detailed assessments require authorized access to the applicable normative editions.

## Engineering reference framework

```{figure} _figures/standards-framework.svg
:alt: Software life cycle and small-team profile provide the process framework; requirements, architecture, information items and testing provide discipline-specific guidance; quality and security apply across the activities.

Complementary roles of the selected references, not a normative hierarchy between publications.
```

| Reference          | Subject                       | Intended adoption                                      |
| ------------------ | ----------------------------- | ------------------------------------------------------ |
| [ISO 12207]        | Software life cycle           | Tailor life cycle processes to the project.            |
| [ISO 29110]        | Very small entities           | Assess the applicable software Basic profile.          |
| [ISO 29148]        | Requirements engineering      | Assess requirements and their management.              |
| [ISO 42010]        | Architecture description      | Assess architecture descriptions and viewpoints.       |
| [ISO 15289]        | Life cycle information items  | Assess binder content, not prescribed file boundaries. |
| [ISO 29119]        | Software testing              | Assess test processes, documentation and techniques.   |
| [ISO 25010]        | Product quality               | Adopt the quality model for quality requirements.      |
| [ISO 27001]        | Information security          | Select applicable risk-based ISMS control practices.   |
| [ISO 5230]         | Open-source license assurance | Assess license compliance practices.                   |
| [ISO 18974]        | Open-source security          | Assess security assurance practices.                   |
| [OpenSSF Baseline] | Open-source project security  | Progressively assess maturity-appropriate controls.    |
| [NIST SSDF]        | Secure development            | Select practices that complement the life cycle model. |

The short names in the table identify the following references and edition baselines:

- [ISO 12207]: ISO/IEC/IEEE 12207:2026.
- [ISO 29110]: ISO/IEC 29110 series, including ISO/IEC 29110-5-1-2:2025 guidance for the software Basic profile; identify its applicable profile specification before asserting conformance.
- [ISO 29148]: ISO/IEC/IEEE 29148:2018.
- [ISO 42010]: ISO/IEC/IEEE 42010:2022.
- [ISO 15289]: ISO/IEC/IEEE 15289:2019.
- [ISO 29119]: ISO/IEC/IEEE 29119 series, initially Parts 2, 3 and 4 (2021 editions).
- [ISO 25010]: ISO/IEC 25010:2023.
- [ISO 27001]: ISO/IEC 27001:2022, including applicable amendments; select relevant controls with reference to ISO/IEC 27002:2022.
- [ISO 5230]: ISO/IEC 5230:2020.
- [ISO 18974]: ISO/IEC 18974:2023.
- [OpenSSF Baseline]: Open Source Project Security Baseline; record the exact revision and maturity level when assessing.
- [NIST SSDF]: NIST SP 800-218, version 1.1.

ISO/IEC/IEEE 15288:2023 is a complementary reference for systems engineering and users' system-level contexts. The project's primary life cycle reference is the software-specific ISO/IEC/IEEE 12207. ISO 9001 and ISO/IEC 27001 organization-level management-system certification are not current project objectives. A selected security control is not evidence that an entire information security management system conforms.

## Applicability to regulated domains

| Reference                  | Intended relevance to Tracey                                                   |
| -------------------------- | ------------------------------------------------------------------------------ |
| MDR, ISO 13485             | Customer quality system and tool-validation context; not device certification. |
| ISO 14971                  | Customer risk traceability; selected risk-based thinking for the project.      |
| IEC 62304                  | Customer medical device software life cycle; not Tracey's intended purpose.    |
| Automotive SPICE 4.1       | Engineering practices and customer process-assessment evidence.                |
| ISO 26262, IEC 61508       | Customer functional safety and software tool confidence considerations.        |
| ISO/SAE 21434              | Customer automotive cybersecurity; selected security practices.                |

The applicability of any regulation or sector-specific standard depends on the user's actual intended use and context. Tracey does not certify a user's product, establish the sufficiency of evidence, or remove the user's responsibility for tool validation or qualification. See [tool assurance](00-d-tool-assurance.md).

## Initial mapping and assessment plan

The following mapping is a starting point for the gap analysis. It identifies relevant existing practices, not verified coverage of individual normative provisions.

| Engineering area          | Existing binder or repository evidence                                             | Assessment reference            |
| ------------------------- | ---------------------------------------------------------------------------------- | ------------------------------- |
| Life cycle and planning   | [Methodology](00-c-development-methodology.md), [continuation](06-continuation.md) | 12207, 29110                    |
| Requirements              | [Software requirements](02-software-requirements.md) and acceptance criteria       | 29148                           |
| Architecture and design   | [Architecture and design](03-software-design.md), decisions and rationale          | 42010                           |
| Testing                   | [Test specification](04-software-test-specification.md), executable tests and CI   | 29119                           |
| Information items         | Version-controlled binder, user guide, test evidence and decision records          | 15289                           |
| Quality characteristics   | [Quality management](00-b-quality-management.md)                                   | 25010                           |
| Improvement               | [Review register](99-review-findings.md), corrective actions and feedback          | 12207, 29110                    |
| Secure development        | Dependency locks, CI controls and release gates                                    | 27001, 18974, Baseline, SSDF    |
| License compliance        | Project license and dependency metadata                                            | 5230                            |

For each selected normative provision, record the source and edition, clause identifier, applicability, rationale for tailoring or exclusion where permitted, project obligation, responsible activity, evidence, assessment result, reviewed revision and unresolved gap. Maintain evidence with the applicable change or release. A declared trace is not itself proof of conformance. Do not copy protected normative text into the public binder; use references and independently authored project obligations.

Distinguish assessed conformity, partial coverage, missing coverage, not applicable (with rationale) and not yet assessed. Record gaps as review findings or planned engineering work and apply the existing disposition and verification workflow. A conformance claim requires an identified scope and the assessment required by the relevant standard; tailoring does not permit arbitrary exclusion of mandatory provisions.

## Traceability of conformance

```{figure} _figures/standards-evidence.svg
:alt: Applicable provisions trace to project process obligations or product requirements, which trace to engineering records or verification scenarios and results, respectively. Both streams support a scoped assessment.

Different kinds of provisions need different evidence. The assessor evaluates evidence, not just the presence of links.
```

The project's own binder is a candidate for dogfooding standards traceability. Illustrative artifact families include standard provisions, process obligations, quality objectives, requirements, verification scenarios, evidence and conformance assessments. This model is a proposal for a project-specific vocabulary, not a change to Tracey's built-in vocabulary or an assumption that configurable vocabulary support has been release-accepted. Preserve existing artifact identities and use actual verified capabilities when introducing live examples.

## Adoption roadmap

1. **Standards-aligned:** document selected editions, applicability and candidate mappings; acquire authorized normative texts and assess gaps.
2. **Demonstrable conformance:** close applicable gaps, document permitted tailoring, maintain evidence and independently review the scoped assessment.
3. **Qualification-ready:** provide version-specific tool assurance evidence that users can reuse in their own qualification or validation.

The long-term aim is the second level; the third is a strategic differentiator. These project maturity descriptions are not standardized capability ratings. External certification is not initially pursued. Any new obligation affecting product behavior or release acceptance follows the [development methodology](00-c-development-methodology.md) and requires agreement on scope.

[ISO 12207]: https://www.iso.org/standard/90219.html
[ISO 29110]: https://www.iso.org/standard/82669.html
[ISO 29148]: https://www.iso.org/standard/72089.html
[ISO 42010]: https://www.iso.org/standard/74393.html
[ISO 15289]: https://standards.ieee.org/ieee/15289/7196/
[ISO 29119]: https://www.iso.org/standard/79428.html
[ISO 25010]: https://www.iso.org/standard/25010
[ISO 27001]: https://www.iso.org/standard/27001
[ISO 5230]: https://www.iso.org/standard/81039.html
[ISO 18974]: https://www.iso.org/standard/86450.html
[OpenSSF Baseline]: https://openssf.org/projects/osps-baseline/
[NIST SSDF]: https://csrc.nist.gov/pubs/sp/800/218/final
