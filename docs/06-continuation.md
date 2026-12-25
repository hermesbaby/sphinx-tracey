# Continuation

**DR;TL:** The extension is implemented and all scenarios are automated. Only the setup of PyPI and GitHub and the first tag remain before the first release.

## Implementation status

- The package in `src/sphinx_tracey/` realizes all requirements. Code and tests cite the identifiers of this specification.
- The implementation refined the specification where it was silent. These rules are marked *refined* in the [requirements](02-software-requirements.md) and should be reviewed by the maintainer.
- ADR-006 and ADR-007 were added. They describe the hook into MyST-Parser and the use of Sphinx by the allocator.
- This documentation is built with sphinx-tracey and sphinx-filetree, as HTML and PDF, without warnings.

## Resolved decisions

| ID | Question | Resolution |
|---|---|---|
| ^OD-01 | MyST integration, protected contexts, plain numbers, supported versions | ADR-006, EXP-01; plain numbers are no identifiers; MyST-Parser 4 and 5 |
| ^OD-02 | Scopes and positions in nested structures and includes | ADR-006, EXP-02; the refined rules in the requirements |
| ^OD-03 | Case-sensitive destinations, native labels, PDF | EXP-03; destinations in authored case, native labels only if they are unambiguous |
| ^OD-04 | Command, editor races, Windows, replacement of files | ADR-007, EXP-04 |
| ^OD-05 | Lifecycle, invalidation, workers | EXP-05; facts in a Sphinx domain, model derived in every build |
| ^OD-06 | Git cache, schema, detached builds, concurrency | EXP-06; the design section on the inventory |
| ^OD-07 | Similarity metric and thresholds | EXP-07; rules per segment instead of a threshold |
| ^OD-08 | Names of settings and directives, JSON schema, severities | The [user guide](01-user-guide.md); severities as native warnings and errors |
| ^OD-09 | Coexistence with sphinx-filetree | EXP-08 |
| ^OD-10 | Package name, publisher, protected tags, first release | Open, see below |

## Remaining before the first release

- [ ] **Review:** Confirm the *refined* rules in the requirements.
- [ ] **PyPI:** Add a pending Trusted Publisher with these values:

  | Field | Value |
  | --- | --- |
  | PyPI project name | `sphinx-tracey` |
  | Owner | `basejumpa` |
  | Repository name | `sphinx-tracey` |
  | Workflow name | `release.yml` |
  | Environment name | `pypi` |

- [ ] **GitHub environment:** Create the environment `pypi`, preferably with a required reviewer.
- [ ] **GitHub rules:** Protect `main` (pull request and passing CI required) and the tags `v*` (no updates, no deletions).
- [ ] **Inventory:** Try the inventory once with a hosted repository and real credentials. The tests only use local repositories.
- [ ] **First release:** Create and push the first tag as described in the [contributor's guide](07-contributor-guide.md#7-release), and install the package from PyPI in a new environment.

After the first release, replace the statements "not yet released" in `README.md`, `docs/index.md` and the [user guide](01-user-guide.md), and give `pip install sphinx-tracey` as the installation command. Obtain sphinx-filetree from PyPI as soon as it is available there.

## Possible extensions

These items are not commitments: other CI systems for the detection of branches, declarations that span several lines, Markdown in notebooks, and paging of large matrices.

## Provenance

The specification of 2026-12-25 consolidated the decisions G-01 to G-17. They superseded paired exclamation marks and hash syntax, configurable identifier patterns, partial and physical-line scopes, forward markers, case-insensitive identities and the deferral of the distributed inventory.

The former repository was renamed sphinx-tracey-old. All 124 tracked files of its commit df87a17f142540311e14a2d4262e921da7df20f7 are preserved with their original paths and blob hashes in the excluded archive under `docs/05-feasibility/_listings/historical/`. Do not delete the archive when deleting the old repository. It is a snapshot of the files, not of the Git history.
