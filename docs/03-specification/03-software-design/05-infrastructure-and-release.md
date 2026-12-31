# Infrastructure and release engineering

## 7. Infrastructure, versioning and publication

The project adopts the exact [sphinx-filetree infrastructure and release design](https://github.com/basejumpa/sphinx-filetree/blob/main/docs/03-software-design.md#71-project-infrastructure-and-technology), adapted to the package name and MyST-dependent semantics. Use Python, Sphinx, MyST, RapidFuzz, Git, MIT license, uv as single environment/dependency/package workflow, committed uv.lock, pytest, GitHub Actions. Linux and Windows are initial acceptance targets; experiments establish the dependency matrix. Actual PDF compilation in at least one CI environment with TinyTeX as the required distribution; do not substitute a different distribution for the dogfood acceptance build. Installed users need neither uv nor a PDF toolchain for ordinary package use. The ordinary implementation workflow installs both distributions into disposable isolated environments from the locked runtime dependencies and checks local authoring, allocation, HTML, index and CLI validation without a release tag. The project's own build, documentation, performance and release jobs use CPython 3.14. The compatibility verification matrix runs the complete test suite and the installed-distribution check on CPython 3.12, 3.13 and 3.14, each on Linux and Windows; the [selection of CI checks](#selection-of-ci-checks) defines when it runs completely. The committed lock selects Sphinx 9.2.0 with Docutils 0.23.2 for CPython 3.13 and newer, and Sphinx 9.1.1 with Docutils 0.22.4 for CPython 3.12, because later Sphinx releases do not support that version. The separate lower Sphinx adapter and HermesBaby stack checks use CPython 3.12. Record actual tested combinations; do not infer exhaustive compatibility from package dependency ranges.

~~~text
sphinx-tracey/
    README.md
    CONTRIBUTING.md
    AGENTS.md
    CLAUDE.md
    .markdownlint-cli2.yaml
    package.json
    package-lock.json
    .vscode/
    LICENSE
    pyproject.toml
    uv.lock
    src/sphinx_tracey/
    tests/unit/
    tests/integration/
    tools/chronver.py
    editors/vscode/
    docs/
~~~

Continuous integration and publication tooling:

~~~text
    .github/workflows/ci.yml
    .github/workflows/docs.yml
    .github/workflows/pages.yml
    .github/scripts/setup-tinytex.sh
    .github/workflows/implementation.yml
    .github/workflows/markdown-lint.yml
    .github/workflows/python-lint.yml
    .github/workflows/vscode-extension.yml
    .github/workflows/vscode-release.yml
    .github/workflows/release.yml
    .github/workflows/release-controls.yml
~~~

Use uv sync --locked, uv run pytest, uv run sphinx-build, uv build and uv publish. Reuse filetree release tooling where applicable rather than invent a divergent procedure. Project-specific ChronVer tag format `vYYYY.MM.DD.i`: UTC real calendar date, nondecreasing dates, globally increasing positive counter starting at one, independent of workflows, never resets at date boundary; allocated when tagging even if release fails. Git tags are immutable version authority. setuptools-scm derives PEP 440 package version (e.g. `v2027.01.05.2` -> `2027.1.5.2`); no manually maintained source/pyproject version. Untagged development builds never publish software distributions; the independent living documentation publication is described below. GitHub run ID/number/attempt are provenance only. Wheel and sdist metadata agree, including sdist rebuild without .git. chronver.py validates calendar/counter and reachability from origin/main.

1. Push strict release tag; validate calendar, counter sequence, unique immutable identity, reachability from origin/main; fetch complete required history, fail closed.
2. Test exact commit across required Linux/Windows matrix, incremental and parallel cases, real HTML/PDF, strict self-documentation builds and independent unit/integration suites.
3. Build wheel/sdist once, use the installed-distribution checker with the locked runtime and exact version, retain SHA-256 manifest and both exact tested artifacts. Reject extra files and mismatched versions.
4. Separate protected publishing job downloads those artifacts, verifies the manifest against the two tested distributions, and runs uv publish using PyPI Trusted Publishing OIDC, minimal job-only publication authority. Require a tag push and successful build/test/documentation prerequisites; no ordinary PR/branch publication. The read-only release preflight rejects absent or incomplete visible tag/deployment rules; include the checked preflight script in the integrity-manifested build bundle and rerun it after the environment approval, immediately before publication. An administrator independently verifies private bypass permissions and the actual PyPI publisher before the first release.
5. Record tag, commit, test results and workflow provenance. Retry only the failed publication job with the same retained tested files when possible; never rebuild after a publication attempt and substitute different bytes. If the original artifact is unavailable or code must change, use the next authorized tag. Never replace a published version with different content. Protect tags; configure PyPI publisher and GitHub release rules first.

Ordinary CI uses a nonpublishing synthetic ChronVer tag in a disposable local clone with no Git remote; it exercises the same build and smoke script, then discards the tag and files. Reject missing tag and corrupt bundle controls. This does not test the actual provider's OIDC exchange or authorize a production release.

The manually started Release Controls workflow runs the same public preflight on demand and keeps its result as CI evidence. It has read-only repository access and uses no deployment environment, secret or OIDC permission; it neither replaces the checks in the release workflow nor authorizes a release.

The release administrator establishes two active tag rulesets for the `v*` name pattern: restricted creation by designated release authorities, and immutable updates/deletions without bypass. The protected `pypi` environment permits only the `v*` tag deployment policy, with an authorized reviewer and no administrator bypass. For the first upload, configure a PyPI pending trusted publisher for project `sphinx-tracey`: owner `hermesbaby`, repository `sphinx-tracey`, workflow `release.yml`, environment `pypi`. Verify authorized actor assignments and exact publisher binding through administrator views; the public preflight does not certify their private details. No API token, production tag or test publication is needed for preparation.

### Continuous documentation publication

The complete rendered specification binder shall be available at <https://hermesbaby.github.io/sphinx-tracey/>. A successful current main-branch documentation build may update the living website independently of production software release. The generated HTML homepage shall offer a prominent link to the complete, compiled PDF immediately after its title. The published PDF and canonical HTML traceability index shall be available at the site root as `sphinx-tracey.pdf` and `index.tracey.json`, respectively. The main HTML build uses the public site URL as its canonical destination; other branches and release-tag builds remain previews without claiming that public destination.

The main-only Pages workflow calls the existing reusable documentation workflow for strict HTML and PDF builds with the same checked-out source revision. The artifact assembly job copies the already verified PDF into the verified HTML tree without rebuilding either output and checks the actual homepage link, PDF and index. Pages publication requires both build jobs and assembly to pass. Feature-branch pushes, pull requests, tag builds and manual runs from non-main refs cannot deploy. A failed build or assembly leaves the previous publication unchanged. Manual Pages runs from main support recovery. The Pages workflow serializes main deployments and uses GitHub's native Pages artifact and deployment actions; only the deployment job receives Pages write and OIDC permissions. Repository settings select GitHub Actions as the publishing source and restrict the `github-pages` deployment environment to main. Pages publication does not create a release tag, package or GitHub release or change the PyPI release gates.

### Release of the VS Code extension

The workflow at `.github/workflows/vscode-release.yml` releases the extension (REQ-073, ADR-028). It starts only with a tag `vscode-vYYYY.MM.DD.i` and does not affect the package release.

1. `tools/vscode_release.py` applies the checks of `tools/chronver.py` to the tags with the prefix `vscode-`: a real calendar date that is not in the future, a contiguous counter, the checked-out commit and its reachability from main. It also requires the published identity and the version `0.0.0` in the sources, and it derives the marketplace version. The release-control preflight requires the tag rules and the protection of the environment.
2. The Python tests compare the expectations of the extension with Tracey at the tagged commit. The extension workflow sets the derived version, runs its checks on Linux and Windows and records the digest of the package.
3. After the approval of the environment `vscode-marketplace`, a job with the only OIDC permission of the workflow verifies the digest and publishes exactly this package. It installs only the locked publishing tool, without install scripts. A repeated run accepts a version that is already published.
4. The same package and its digest are attached to a GitHub release. Its notes list the changes of the extension since its previous release.

The release administrator prepares the publication once. The environment `vscode-marketplace` permits only deployments of the tags `vscode-v*` and requires an authorized reviewer. The Trusted Publishing policy of the marketplace publisher `hermesbaby` names the owner `hermesbaby`, the repository `sphinx-tracey`, the workflow `vscode-release.yml` and the environment `vscode-marketplace`. The public preflight cannot verify this policy.

### Selection of CI checks

The CI workflow at `.github/workflows/ci.yml` is the only entry point for the checks of a change. It runs once for each state of a pull request, once for each integration into main, every night on main and on manual request. A newer state of a pull request cancels the run of the previous one. A push to a branch without a pull request starts no checks. The lint, documentation, implementation and extension workflows are reusable parts without triggers of their own, except for manual runs. On main, the Documentation Pages workflow builds the documentation instead, so that it is not built twice.

`tools/ci_scope.py` selects the checks from the changed files. It omits a check if the change cannot affect its result. It also defers combinations and measurements that rarely differ to the nightly run and the release. It selects everything if the change is unknown.

| Change                                                      | Tests          | Documentation builds | Reference performance              |
| :---------------------------------------------------------- | :------------- | :------------------: | :--------------------------------- |
| Documentation only (`docs/` and Markdown files in the root) | Documentation  | If affected          | No                                 |
| Package source                                              | Representative | Yes                  | After the integration              |
| Dependencies, the lock or the implementation workflow       | Full           | Yes                  | After the integration              |
| Any other file, including tests and development tools       | Representative | If affected          | After the integration, if affected |
| Nightly run, release, manual run or unknown change          | Full           | Yes                  | Yes                                |

Changes in `editors/vscode/` also run the workflow of the VS Code extension, on Linux and Windows. It checks the types, runs the comparison and editor tests of TST-57 and packages the extension. A nightly, manual or unknown change always includes it. A change of the grammar in the package source reaches it through the expectations: the Python tests fail until the expectations in `editors/vscode/` are updated.

Every selection runs the complete test suite. The selections differ in the combinations of Python version and platform:

| Tests          | Linux               | Windows             | Installed distributions and compatibility jobs |
| :------------- | :------------------ | :------------------ | :--------------------------------------------- |
| Documentation  | 3.14                | None                | No                                             |
| Representative | 3.12 and 3.14       | 3.14                | Yes, for the same combinations                 |
| Full           | 3.12, 3.13 and 3.14 | 3.12, 3.13 and 3.14 | Yes                                            |

The representative combinations contain both locked dependency stacks and both platforms. Python 3.13 uses the same locked stack as the primary version 3.14. The nightly run finds a defect that only an omitted combination shows, at the latest one day after the integration. The release workflow always runs every check. The reference performance is measured after the integration into main, not for a pull request; for an earlier result, start the Implementation workflow manually on the branch.

The test job distributes the tests to all processors of the runner. The performance measurement is a separate, serial job.

The job `CI result` always reports a result and accepts only the omissions that the selection intends. It is the required check for the branch protection.

Every job has a time limit. The installation of native Ubuntu packages has a limit for each of three attempts, because an installation without a limit once blocked a job. Actions of the GitHub organization use their major version; the third-party action for uv uses a fixed commit.

### Development and maintenance workflow

Follow the [development methodology](https://hermesbaby.github.io/engineering-handbook/02-methodology.html) for all development increments, including Initial Assessment, Definition of Ready, the conditional feasibility activity and feedback paths. During development of the first production-grade version, make incremental commits for minor steps and use feature branches for major steps. Integrate completed feature branches with merge commits into the default branch (main) after successful applicable tests; no pull requests during this phase. Keep commits coherent and reviewable, preserve the history of incremental work and keep the default branch buildable. The implementation and release acceptance gates remain mandatory.

Once the first production-grade version has been accepted and the maintenance phase begins, switch to a pull-request workflow: changes are developed on branches, reviewed and checked by CI before merging into the default branch. Configure repository protections to support this workflow at the transition. The release tag and publication procedure remains unchanged.

Create and maintain a root CONTRIBUTING.md linked from README, covering onboarding, development commands, conventions, tests and traceability, the two-phase contribution workflow, documentation/evidence, and release procedure.

### Source quality gates

Maintain readable Markdown source, including vertically aligned pipe-table separators and delimiter rows, and consistent Python source structure, imports and formatting. The root Markdownlint CLI2 configuration and Ruff configuration in pyproject.toml are authoritative. Markdownlint is a development-only npm dependency locked by package-lock.json; Ruff is a development-only uv dependency locked by uv.lock. Node.js is not a runtime dependency of the Python package. The VS Code extension has its own npm project and lock in `editors/vscode/`.

Run independent, non-mutating Markdown lint and Python lint/format checks in GitHub Actions for every pull request and every integration into main. Both workflows also support manual runs. Documentation builds and implementation tests follow the [selection of CI checks](#selection-of-ci-checks). Applicable quality checks must pass before integration; a lint check is not a replacement for strict documentation builds or behavioral tests.

Use the same configurations locally and in CI. The optional committed VS Code workspace recommends compatible extensions and enables safe fixes on save. Preserve original historical experiment evidence and deliberate parser fixture inputs through narrow, documented exclusions. Fix violations by default; do not broaden exclusions to bypass checks. CONTRIBUTING.md describes the conventions and commands for everyone; root AGENTS.md is the canonical AI instruction file and CLAUDE.md delegates to it.

### Dogfooding

The recovered implementation is now enabled for strict HTML/PDF documentation CI using the locked uv environment. Changes to package source also trigger documentation builds because of dogfooding. Changes to normative requirements, test specification or the feasibility index trigger implementation CI because the executable trace-coverage checks read those sources. Linux implementation CI uses the same pinned TinyTeX setup for actual PDF integration fixtures. Release invokes the full acceptance tests with expected failures disabled and requires both extensions in strict documentation builds; an incomplete current specification or absent Filetree blocks publishing.

Bootstrap docs with MyST and filetree. Obtain sphinx-filetree from PyPI when available; if it is not available on PyPI at the time, use its [Git repository](https://github.com/basejumpa/sphinx-filetree) as a direct documentation/development dependency, pinned to a specific Git commit and recorded in uv.lock. This is not a production runtime dependency of sphinx-tracey. Native toctree fallback is permitted only for an interim preview when filetree cannot be obtained; it does not satisfy the dogfooding or release gate. Enable Tracey capabilities progressively only once implemented; final release candidate must build its own docs under strict HTML and actual PDF with both extensions. Documentation items exercise definition-list entry, row and heading scopes and test coverage; examples remain literal. Enable MyST's deflist extension; use definition lists for item-ID/definition-only collections and retain tables with additional structured columns. This is supplementary integration evidence, not independent exhaustive verification.

Each directive increment contributes a useful live invocation to the binder (for example a requirement/test matrix or a filtered trace list). Keep view output derived and outside semantic discovery. Require actual output semantics and destinations in each supported builder, and verify intentional omission or other specified behavior in unsupported builders. The project documentation is the integrated dogfood corpus; isolated fixtures remain necessary for independent assertions and error cases.

#### Required dogfood build targets

The documentation workflow at `.github/workflows/docs.yml` builds independent HTML/PDF matrix jobs for changes to documentation, production code, the workflow, its setup scripts and relevant dependency configuration. It supports manual dispatch and reusable invocation: the CI workflow invokes it for pull requests, and the Pages workflow invokes it for path-filtered pushes to main. Install the locked project environment via uv. The TinyTeX setup script pins the release archive and checks its SHA-256, installs required packages, verifies the tool paths and records the actual revisions. Both successful outputs are uploaded separately (sphinx-tracey-html and sphinx-tracey-pdf); job-specific diagnostics and environment manifests are uploaded even on failure. The intermediate Tracey-enabled builds do not constitute full dogfooding without Filetree. The release workflow requires both extensions and complete current acceptance coverage.

The same documentation source tree and release candidate shall produce both outputs. Configure the LaTeX document explicitly in docs/conf.py with root_doc, target sphinx-tracey.tex, document type/theme howto, and pdflatex as the selected engine. The compact article-style document includes the complete toctree, not only selected pages. The cover, running header and footer follow the [documentation identity and provenance convention](../../05-development-and-maintenance/01-engineering-tailoring.md#pdf-document-identity); these repository-local LaTeX customizations do not change Tracey semantics.

~~~sh
uv run sphinx-build -M html docs docs/_build -W --keep-going
uv run sphinx-build -M latexpdf docs docs/_build -W --keep-going
~~~

Use a pinned [TinyTeX release](https://github.com/rstudio/tinytex-releases) in the PDF build environment, install any required LaTeX packages with tlmgr, and use TinyTeX's pdflatex and latexmk via PATH (rather than a system TeX distribution). Record the selected release, TeX Live/package versions and tool paths in the build evidence. Provision the complete required package set, including latexmk, before the release gate; missing packages or a failed LaTeX compilation fail the PDF job. A successful Linux bootstrap with TinyTeX v2026.12.04 needed the additional packages capt-of, cmap, eqparbox, fncychap, footnotehyper, hypcap, tabulary, ellipse, pict2e and txfonts; install and verify the required package set in CI, revising it if the documentation changes. Retain the tested package revision manifest rather than relying on an unrecorded live repository. The Linux CI environment must provide make and any other native build prerequisites. The runtime package and HTML-only development environment do not require TinyTeX.

Archive docs/_build/html/ and docs/_build/latex/sphinx-tracey.pdf as independent CI artifacts, together with build diagnostics. Check that the PDF is nonempty and readable, includes all active documentation sections and has valid expected native/Tracey/external hyperlinks and bookmarks. Generating only .tex files, using another TeX distribution, or building only HTML does not fulfill the dogfood release gate. An interim bootstrap build may run before either extension is available, but does not count as final dogfooding.
