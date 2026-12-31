# Current project status

**DR;TL:** The first production release, [2026.12.31.1](https://pypi.org/project/sphinx-tracey/2026.12.31.1/), is published and verified. The project is in the maintenance phase. The [release record](08-evidence-ledger/04-publication-and-maintenance.md#first-production-release-2026-12-31) contains the evidence.

## Release status

The approved Release 1 scope is integrated, verified and accepted. The external release controls are configured. No blocking review finding is open. The project's own build uses Python 3.14 with the corrected Docutils. RF-020 remains a monitored residual risk on Python 3.12 only, within the trusted native-source boundary.

Since the release, declarations accept an optional colon after the predicate. The [change record](08-evidence-ledger/04-publication-and-maintenance.md#optional-colon-in-relationship-declarations-2026-12-31) describes the effect on existing documents. This change is not part of a published version yet.

## Next activities

- Configure the protection of the default branch so that it requires pull requests and passing checks.
- Limit the duration of the native tool installation in CI, which stopped responding once during the release preparation.
- Correct the PDF layout of listings that continue on the next page, so that unrelated text changes cannot exceed the page height.
- Update the GitHub actions that still target the deprecated Node.js 20.
- Implement and validate the local Lucide extension against its separate component specification. This documentation enhancement does not change the approved Tracey runtime scope or release authorization.

The [development plan](06-development-plan.md) preserves the approved work-package structure and original technical decisions. The [evidence ledger](08-evidence-ledger/index.md) retains the detailed dated records, including failed experiments, revisions and CI references. The [review register](07-review-findings.md) is authoritative for individual findings.

This page summarizes recorded evidence rather than rechecking external administrator configuration or dependency advisories. Contributors should establish the current baseline before acting.
