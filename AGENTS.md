# AGENTS.md

## Purpose
`azure-functions-doctor` is a Python CLI that diagnoses common Azure Functions project issues.

## Repository Identity

- Project: `azure-functions-doctor`
- Project type: Python library and CLI
- Runtime scope: Azure Functions Python v2 programming model
- Minimum supported Python: `3.11`
- Packaging: `pyproject.toml` with Hatch

## Root vs Docs

Use the repository root for engineering and planning documents:

- `AGENTS.md`: contribution and automation rules
- `DESIGN.md`: architecture and design principles
- `PRD.md`: product scope and user-facing goals

Use `docs/` for user-facing documentation only:

- installation
- usage
- API reference
- examples
- diagnostics and guides

If a change materially affects behavior, architecture, or project positioning, update the
relevant root document in the same pull request or commit series.

## Read First
- `README.md`
- `CONTRIBUTING.md`
- `docs/agent-playbook.md`

## Working Rules

### Contributor-reserved issues

- **Reserved for outside contributors:** An issue labeled `good first issue` or `help wanted`, or already assigned to or actively claimed by an external contributor, is reserved for human-led outside work, including AI-assisted contributions directed and reviewed by that contributor. Unlabeled, unclaimed issues are not automatically reserved.
- **Owner and automation exclusion:** The repository owner, maintainer-operated coding agents, bots, and scheduled backlog-cleanup work must not claim, self-assign, implement, open competing PRs for, close, silently re-scope, or remove the reservation labels from reserved issues. General instructions to "clear the backlog", "fix all issues", or "prepare a release" do **not** waive this restriction.
- **Check before working:** Inspect issue labels, Assignees, comments, and existing/open linked PRs before any maintainer-driven or automated implementation. If work is reserved or someone is already contributing, stop the overlapping implementation. Do not reclaim work, unassign people, or expire a claim automatically.
- **External contributors:** Anyone may work on an unclaimed issue and submit a PR without prior approval, self-assignment permission, or use of the maintainer's tools. A comment to coordinate is welcome, not required; coordinate before overlapping an active contributor. Human-directed AI assistance is welcome.
- **Maintainer role:** Maintainers may clarify requirements, perform non-destructive triage, offer help, run protected checks, review and merge external PRs, and manage assignments after coordinating with contributors.
- **Issue-specific exception only:** Changing a reservation requires an explicit maintainer decision recorded on the **specific issue**, after checking current claims/PRs and agreeing on a handoff with any active contributor. A broad automation or backlog request never counts. Do not silently remove labels or close a reserved issue.
- These are human/agent workflow rules, not GitHub permission enforcement. Existing CI, review, release and branch protection rules still apply.


- Security evidence, release audit policy, exceptions and inspection trust limits: see [SECURITY.md](SECURITY.md).

### Test Coverage
- Maintain test coverage at **95% or above** for committed changes and PRs.
- For optional local verification, run `hatch run pytest --cov --cov-report=term-missing -q`; required GitHub CI remains authoritative.
- Any PR that drops coverage below 95% must include additional tests to compensate.
- Keep diagnostics deterministic and user-facing messages actionable.
- Prefer extending existing rule patterns over introducing one-off flows.
- If a CLI option or exit code changes, update docs and tests in the same change.
- Preserve Python 3.11+ compatibility declared in `pyproject.toml`.

### Test suite maintainability
- Before adding a test, identify the distinct public behavior, user-visible regression, failure mode or required local verification it protects. Prefer extending an existing case or fixture over creating a parallel test module; retain independently meaningful diagnostic rule, environment and exit-code differences.
- Use representative parameter sets rather than redundant Cartesian products. Avoid testing incidental implementation details or adding a second assertion of the same contract solely to increase coverage. Simplify repeated setup and maintainer-tool checks only when equivalent protection remains.
- In ordinary PR review, explain material increases in test count or runtime using collected cases, existing pytest duration reports and the behavior protected. For test-only consolidation, show before/after evidence and identify retained coverage. No arbitrary test-count ceiling, separate audit framework or mandatory new CI job.
- Preserve the existing coverage floor, compatibility, security, applicable integration and release gates. Do not remove tests solely because another repository has similar tests. Keep this repository independently buildable, testable and releasable; do not add a shared test repository, central CI or cross-repository testing dependency.

### Documentation & Translations
- English (`README.md`) is the **canonical** source of truth for all documentation. Translated READMEs (`README.ko.md`, `README.ja.md`, `README.zh-CN.md`) are **best-effort**, community-maintained, and may lag the English source.
- Translation sync is **not** required in the same PR as an English change, and a PR is **never** blocked by translation drift. Update translations opportunistically; when you do, keep them faithful to the current English source.
- Each translated README carries a staleness banner linking back to the canonical English README. Keep that banner in place so readers always know the translation may be out of date.

### Action Pinning
- All external `uses:` references in `.github/workflows/` must be SHA-pinned per `CONTRIBUTING.md` § "GitHub Actions Pinning". The PyPA publish action and local composite actions (`uses: ./...`) are the only documented exceptions and must carry an inline comment at the call site.

## PR review outcomes (common decision rules)

Apply the same outcome rules to human-authored and AI-assisted PRs. Review the actual diff, linked issue, compatibility, tests, documentation, safety and risks on the **current head commit**.

- **`APPROVE`** when the reviewed code has no substantive blocking finding. An optional improvement may be suggested in the approval; do not leave a clean external PR at `COMMENT` solely because of non-blocking polish. Re-evaluate if the head changes.
- **`REQUEST_CHANGES`** for a concrete must-fix correctness, regression, test, compatibility, security, safety or policy finding. Point to the affected code and an observable failure/acceptance condition; re-review after a fix.
- **`COMMENT`** for a question, preliminary/undecided review, or a non-decisional note. For a PR authored by the same GitHub account, GitHub self-approval is unavailable: record review findings honestly instead of manufacturing an independent approval.
- **Approval is not CI or workflow authorization.** A code review may be approved before CI finishes, but `action_required`, pending, failed, stale, skipped required checks or a workflow awaiting an external-contributor run authorization are **not** passing CI. The workflow-run authorization is separate from a PR `APPROVE`.
- **Merge only after all applicable gates.** Check required statuses on the final head, unresolved threads, repository-specific integration/security/independent-review requirements, protected paths and the maintainer's explicit merge decision. AI/bot output is advisory, never human approval or executed-test evidence. An approval never waives a release/publishing gate, permits admin bypass of failing checks, or authorizes automatic merging of security/workflow changes.

This section standardizes review **outcomes**, not branch protection, required reviewer counts, contributor reservations, release cadence or project-specific safety gates.

## Unified PR Review and Merge Policy

Agents must not request or re-request GitHub Copilot code review on pull requests,
including after new pushes. Do not wait for a Copilot review before merging.

The same review and merge criteria apply to changes written by humans,
OpenCode, Codex, Claude Code, ChatGPT, Copilot, or other coding tools.
No mandatory AI reviewer, Oracle design/post review, or tool-specific
approval route exists. AI review outputs are **advisory**.

1. Keep changes focused with tests and affected documentation; provide
   accurate information about validations actually performed.
2. **GitHub CI** required status checks on the final relevant PR head are
   authoritative for automated validation. Local tests are recommended,
   not a separate merge gate. Keep this repository's coverage, packaging,
   security, documentation and Azure integration/release safeguards.
   No runner-hosting model is assumed by this policy.
3. Review correctness, compatibility, maintainability and security.
   AI feedback is optional context, never human approval or proof of tests.
4. Address or disposition findings, recheck required GitHub CI, and
   let the responsible maintainer make the final merge decision.
   Independently scrutinize changes to credentials, CI permissions,
   release/publishing and other high-impact security-sensitive paths.

## Issue Conventions

Follow these conventions when opening or editing issues in this repository.

### Repository scope

- Explain the problem, proposed work, acceptance criteria, and priority using
  verified evidence and user impact in this repository.
- Apply reusable ideas to this repository's actual code, configuration, and
  conventions. Another project's policy or implementation is not evidence that
  the same requirement applies here.
- Remove copied project names, issue links, process labels, and release
  assumptions that are unrelated to the requested work.
- Keep relevant technical evidence and source attribution, including actual
  dependencies, integrations, upstream defects, and official documentation.
  Explain the relationship and the work owned by this repository. Apply the
  same local-evidence requirement to explicitly requested comparisons.
- Before creating or editing an issue, search for duplicates and review every
  project name and repository link in the title and body. The issue must be
  understandable without following an unrelated project's issue or policy.
- After saving, fetch the issue again and verify the saved title, body, and
  labels before reporting completion. Apply these checks to issues created
  through the API or CLI as well as through the issue forms.

### Title

Titles for issues, pull requests, and commits follow the **Title Convention** in [`CONTRIBUTING.md`](CONTRIBUTING.md#title-convention), the single source of truth for the format and the allowed types.

### Body

Use the following sections, in order, omitting any that do not apply:

```
## Context
What problem this issue addresses and why now. Note the target release (e.g. vX.Y.Z) here if known.

## Acceptance Checklist
- [ ] Concrete, verifiable items.

## Out of scope
- Items intentionally excluded, with links to the issues that track them.

## References
- Relevant issues, PRs, ADRs, official documentation, and documented dependencies or integrations.
```

### Labels

- Apply at least one type label: `bug`, `enhancement`, `documentation`, or `chore` (`ci`, `test`, `question` where they fit).
- Every new issue gets `needs-triage` (issue forms and the `Triage new issues` workflow add it automatically; add it yourself when creating issues programmatically). **Do not remove it until validity, duplicate checks, repository scope, type, priority, and size have all been confirmed and saved.**
- Priority uses exactly one of the exact GitHub label names `priority: critical` / `priority: high` / `priority: medium` / `priority: low` (lowercase values; a space follows the colon). Never write P0/P1/P2.
  - `critical` — fix now: security issue, data loss, broken released package, or blocked release pipeline.
  - `high` — address before the next planned release; serious impact or no reasonable workaround.
  - `medium` — normal planned work; a workaround exists or scope is limited.
  - `low` — opportunistic polish or non-urgent improvement.
- Priority may be provisional while `needs-triage` is present. An external contributor without label permissions should describe urgency in the issue body.
- Give each actionable issue exactly one effort label using the **exact case-sensitive GitHub label names**: `size: XS` (up to half a working day), `size: S` (about one working day), `size: M` (about two to three working days), `size: L` (about four to five working days), or `size: XL` (more than five working days). Include implementation, tests, CI and docs in the estimate. These are estimates, not deadlines. Split independent or multi-concern work into focused repository-specific issues; retain `size: XL` only when a cohesive task cannot reasonably be split and its scope is justified. For umbrella trackers, size the tracking work itself, not the sum of child issues, and size each child independently.
- Completing triage is a deliberate maintainer/authorized-agent action: verify the issue is actionable, not a duplicate, has its appropriate type/area labels, **one `priority:*` and one `size:*` label**; then remove `needs-triage`. If any decision remains uncertain, leave `needs-triage` and record what is missing. Do not remove it merely because a priority label was assigned.
- Each triage pass must re-evaluate the **entire open-issue backlog in this repository** (not just the newest issue) for relative urgency, impact, release blockers, dependencies, duplication, and effort. Keep priorities consistent, adjust stale priority/size labels when evidence or scope changes, and state which issues should be addressed first. Reapply `needs-triage` if a material scope change invalidates a prior assessment.
- Use exactly one label from the four `priority: ...` values and one from the five `size: ...` values per actionable open issue. Priority is based on impact/urgency, not size; a small security defect may outrank a large enhancement. Do not introduce a separate ranking, project board, or shared cross-repository tracker.
- Add `area:*` labels when they exist in the repository.
- Use `blocker` only when the issue blocks a release.
- There is no work-in-progress label. Open unfinished pull requests as Draft PRs, and link the issue with `Fixes #N` so its in-progress state shows on the issue.

### Umbrella issues

When splitting a large piece of work into focused issues, keep the umbrella open as a tracker that links each child issue with a checkbox; close it once every child is closed or explicitly deferred.

### Project management model

This repository is **issue-based, not milestone-based**. Track and group work using issues plus the existing label taxonomy — do **not** introduce parallel structures.

- Plan and group multi-issue efforts with an **umbrella tracker issue** (see above) plus the existing `priority:*` labels. Do **not** create GitHub Milestones — none exist by design, and their absence is an intentional signal, not an oversight.
- Do **not** invent new label taxonomies (e.g. `epic:*`, `vNext`, release-tag labels) to group work. Reuse the approved `priority:*` and `size:*` labels, existing `area:*` labels, and umbrella issues. Propose other new labels in discussion and wait for explicit approval before creating them.
- Treat optional or tentative suggestions ("we could…", "it might be nice to…", "it would be okay to…") as **discussion, not a directive**. Confirm intent before making any structural change to how work is tracked (milestones, labels, project boards, issue hierarchies).
- Before adding any organizational structure, check whether the repository already has an established convention. A category being empty or unused (zero milestones, no `epic:*` labels) is evidence to follow the existing pattern, not to introduce a new one.

## Validation
- `make test`
- `make lint`
- `make typecheck`
- `make build`

## Release Process

Three tools, one job each. Nothing else participates.

| Tool | Owns |
|---|---|
| **Release Please** | version decision, `__version__`, `CHANGELOG.md`, Release PR, tag, GitHub Release |
| **GitHub Actions** | verification, real-Azure e2e, PyPI publish |
| **Hatch** | building the Python package (reads `__version__` from `src/azure_functions_doctor/__init__.py`) |

- **Do NOT manually edit version strings, `CHANGELOG.md`, `.release-please-manifest.json`, or tags.** Release Please owns all of them. The public-API test reads `__version__` against `importlib.metadata.version(...)`, so no test changes are needed when bumping.
- Releases are driven by **Conventional Commits** on `main`, but only **user-facing** types cut one: `fix:` → patch, `perf:`/`revert:` → patch, `feat:` → minor, `feat!:`/`fix!:`/`BREAKING CHANGE:` → breaking. While this package is pre-1.0, `bump-minor-pre-major` keeps a breaking change on the `0.x` line.
- **`docs:`, `ci:`, `chore:`, `test:`, `build:`, `style:` and `refactor:` do not cut a release.** They are marked `"hidden": true` in `release-please-config.json`, which keeps them out of `CHANGELOG.md`; when a batch of commits contains nothing else, the release notes render empty and Release Please logs `No user facing commits found since <sha> - skipping` and opens no Release PR. Merging such a PR and seeing no version change is the intended outcome, not a broken pipeline. A breaking change still releases whatever its type is.
- There are **no release Makefile targets**. `make release-*`, `make changelog`, `make tag-release`, and `make publish-pypi` were deleted; a local `hatch publish` would have skipped every gate below.

### Release cadence (maintainer decision)

- **Normal:** merge at most one planned Release Please release PR per week,
  and only when meaningful user-facing changes are verified and ready.
  Skip empty weeks. An open Release PR is a candidate, **not** a timer or
  permission to publish immediately.
- **Urgent exception:** dangerous false diagnostic guidance, sensitive diagnostic output, broken GitHub Action behavior, or failed tagged candidate. Record
  actual user impact and why waiting is unsafe in the Release PR. Never
  apply an automated cooldown to a justified security/hotfix release.
- Before merging a routine release, review the latest **actually published
  PyPI version** (not merely the GitHub Release), grouped features/fixes,
  pending corrective work, migration implications and certification.
  For this repository, explicitly verify CLI diagnostic accuracy and security, plus the separate rolling v1 GitHub Action major ref.
- Release Please alone controls version, changelog, release PR and tags.
  No release PR auto-merge, scheduled tag publication, tag movement or
  PyPI-gate bypass. See [release process](docs/release_process.md#release-cadence).

### Flow

```
feat:/fix: PR merged into main
        |
  Release Please  ->  Release PR (version + CHANGELOG)
        |  maintainer reviews and merges
  tag vX.Y.Z + GitHub Release
        |
  publish-pypi.yml  (started by the tag)
        build -> lib-tests -> doctor-runtime-gate
              -> azure-e2e -> PyPI
```

1. Merge Conventional-Commit PRs into `main`. Release Please keeps an open **Release PR** showing exactly what the next release would be.
2. Merging that Release PR is the act of cutting a release.
3. Release Please tags the release commit and publishes the GitHub Release. The tag starts `publish-pypi.yml`.
4. Every verification tier runs in that one workflow. PyPI upload happens only if all of them pass.
5. Update `docs/changelog.md` separately if needed. It holds hand-maintained version history and migration notes, and Release Please does not touch it.

**Certification is an in-chain gate.** `azure-e2e` deploys to real Azure and runs the live e2e suite at the same ref being published, so it covers the exact published commit by construction. There is no separate certification step to dispatch, and no cross-run SHA or freshness matching to get wrong.

**`RELEASE_PLEASE_TOKEN` is load-bearing.** It is a fine-grained PAT stored as a repository secret. The default `GITHUB_TOKEN` cannot trigger other workflows, which would leave the Release PR without the required status checks — permanently unmergeable — and would stop the tag from starting `publish-pypi.yml`. The PAT grants repository write only; PyPI upload uses OIDC Trusted Publishing and cannot be reached with it. **Fine-grained PATs expire**: when it does, no Release PR appears. Regenerate it and update the secret before the expiry date.

### Tiered runtime verification (what gates a release)

Every tier runs inside `publish-pypi.yml` on the tag, and **all of them gate the upload**:

| Tier | Catches |
| --- | --- |
| `build` | tag/`__version__` mismatch; produces the one artifact that is later uploaded |
| `lib-tests` | library unit regressions |
| `doctor-runtime-gate` | installs the candidate wheel, asserts the installed version matches the release, then runs the package's own CLI (`azure-functions-doctor doctor --path examples/v2/http-trigger --profile minimal`) from the installed wheel. Unlike a host-boot smoke, this imports and exercises this package's primary runtime surface (the diagnostic CLI) end to end. |
| `azure-e2e` | cloud-only drift — deploys to real Azure, runs the live e2e suite, uploads an `azure-cert` record |
| `publish` | uploads the exact artifact `build` produced; it never rebuilds |

### Recovery
- **Any gate failed.** Nothing was uploaded, so the version is still free. `publish-pypi.yml` runs automatically on every `v*` tag push, and `workflow_dispatch` is its recovery path for re-running that same trigger manually — it takes **no inputs**; the workflow reads the version to verify from `github.ref_name`, so the dispatch **ref** must be the existing tag itself: `gh workflow run publish-pypi.yml --ref vX.Y.Z` (not `--ref main` with a `tag=` input — that input does not exist, and dispatching against `main` would compare the package version against the literal ref name `main` and fail the check even if it were accepted). Use this to retry the *same unchanged* tagged candidate after an external or transient gate failure (a flaky Azure deploy, a PyPI outage, a runner hiccup). If the failure instead requires a code or workflow correction, fix forward on `main` and let the next Release PR cut a new version — never move or reuse a tag to make a changed commit appear to be the same release candidate.
- **A tag exists but was never published.** A valid resting state. Re-run publish, or abandon the version and let the next release take the following number.
- **Release PR stopped appearing.** First check that `RELEASE_PLEASE_TOKEN` has not expired. Then check for a stale `autorelease: pending` label on an already-merged Release PR — Release Please treats that as a release still in flight and will not open another. This failure is silent: the workflow still reports success.
- **Break-glass (automation unavailable).** Bump `__version__`, match `.release-please-manifest.json`, commit, tag, and push. The tag starts the same gated workflow — never bypass it.

### Post-release verification

**Verify the release against the dogfood cookbook.**

Once **Publish to PyPI** succeeds, confirm the downstream consumer still passes on the freshly published version:
- In [`azure-functions-cookbook-python`](https://github.com/yeongseon/azure-functions-cookbook-python), upgrade to the new release (`hatch run pip install -U "azure-functions-doctor>=X.Y,<1"`) and run `make test`.
- Treat any new `RuntimeWarning`/`DeprecationWarning` surfaced by this library during the cookbook run as a release-blocking signal — decorator-order and API-drift problems are reported as warnings, so a clean run (zero warnings from this package) is part of the release gate.
- If the cookbook pins a lower bound (`azure-functions-doctor>=X.Y,<1`), bump it to the new minor in the same verification PR so examples are tested against the version they advertise.
- A release is **not** considered done until the cookbook passes on the published version.

## Golden Commands

Use Makefile entry points only. Do not bypass the Makefile in CI or contributor guidance.

| Purpose | Command |
| --- | --- |
| Environment setup | `make install` |
| Format code | `make format` |
| Check formatting (`src`, `tests`) | `make format-check` |
| Lint | `make lint` |
| Type check | `make typecheck` |
| Tests | `make test` |
| Coverage | `make cov` |
| Full validation | `make check-all` |
| Docs build | `make docs` |
| Package build | `make build` |

## Compatibility Rules

- Runtime code must remain compatible with Python `3.11`.
- Public APIs must be fully typed.
- Avoid silent behavior changes.
- Breaking changes require explicit documentation and versioning discussion.

## Testing Rules

- Public APIs require tests.
- Bug fixes require regression tests.
- Representative and complex examples must remain smoke-tested.
- `make check-all` is the minimum merge gate.
- Each new test must cover a distinct public contract, regression or failure mode. Reuse existing fixtures and parameterization, and do not add a test that duplicates an existing one in another module. Explain material test-suite growth (count, runtime) in the PR.

## Commit Rules

Titles for issues, pull requests, and commits follow the **Title Convention** in [`CONTRIBUTING.md`](CONTRIBUTING.md#title-convention), the single source of truth for the format and the allowed types.

## Pull Request Writing

- Make the title identify the concrete component and change in plain English; do not use unexplained internal risk codes (such as `R3`), review-round counters, phase IDs, or vague process jargon. Retain established technical terms and the Conventional Commit type, scope, and breaking-change marker.
- Make the description understandable without reading prior agent sessions or linked issues. Describe the actual risk and affected behavior in words, separate published changes from planned or local-only work, and preserve required review evidence and explicit maintainer authorization.
- When creating, updating, or reviewing a PR, check the title and description for these points and correct unclear wording before merge. Do not change release-generated or dependency-bot titles solely for style.

Write issue, pull request, and commit titles using the repository's title convention in `CONTRIBUTING.md`. PR descriptions are for contributors and maintainers, not an internal agent transcript.

- Explain what changed and why in plain English. Use a concise summary, important changes, actual validation results, and related issue links.
- Include meaningful compatibility, safety, or migration details when relevant. For stacked PRs, state dependencies and merge order.
- Preserve important test evidence and distinguish local checks from pending GitHub CI. Do not claim an unrun check passed.
- Do not include routine agent-review attempts, tool availability reports, raw reasoning logs, empty risk fields, or elaborate audit vocabulary in the PR body. Keep substantial outstanding findings visible.
- Apply these rules equally to Codex, Claude, OpenCode, Copilot, and human contributors. Review the saved PR title and body after posting.
- Follow `docs/review-evidence-policy.md` for additional security-sensitive or publishing review requirements; required CI and maintainer decisions remain unchanged.

## Agent Rules

When using AI-assisted development:

- Prefer small, reviewable changes.
- Do not guess about behavior that can be verified.
- Follow this repository's established structure, scope, and contribution rules.
- Update docs, examples, and tests together when behavior changes.

## Final Rule

If it is not automated, it will drift.
If it is not documented, it is not a stable rule.

## Merge Policy

- `main` requires a pull request, every required status check green, and all conversations resolved. It requires **zero approving reviews**: `yeongseon` is the only account with push access and GitHub forbids approving your own PR, so a required approval could only ever be met by an administrator bypass. The required checks are what guard `main`.
- **Never use `gh pr merge --admin` to skip a failing or pending required check.**
- Review is still expected, just not enforced. An AI review (`COMMENTED`) is not an approval.
- **Dependabot:** `pip` patch/minor updates auto-merge on green CI. `github-actions` updates never auto-merge — confirm each pinned SHA matches its claimed tag (`git ls-remote --tags <repo>`, compare against the dereferenced `^{}` commit) before merging. `dependabot-automerge.yml` enforces the split on all three of its auto-merge paths (security fast path, 3-day maturity, scheduled sweep). A `pip` update auto-merges only when it changes `pyproject.toml` alone and leaves the published requirements unchanged (runtime dependencies, extras other than `dev`/`docs`, `requires-python`, build requirements); anything else is merged by a maintainer.
- If a second maintainer ever gets push access, raise the approval count back to 1.

## Branch Hygiene

- Merged PR branches are deleted automatically ("Automatically delete head branches" is enabled on this repository); keep that setting on.
- When merging from the CLI, always pass `--delete-branch` (e.g. `gh pr merge --squash --delete-branch`) so the head branch is removed.
- Never delete `main` or `gh-pages`, and never delete a branch that still has an open PR.
- Run `git fetch -p` periodically to prune stale local tracking refs.
