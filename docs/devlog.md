# Dev Log

*Short dated entries: what broke, what you tried, what fixed it, what you learned.
These become your interview stories ("tell me about a hard bug").*

## 2026-11-08: Project setup

- Set up repo structure, CI (ruff, mypy, pytest) and security scans (gitleaks, semgrep, pip-audit, zizmor).
- Learned: GitHub Action tags can be rewritten by attackers (trivy-action, March 2026), so pin to commit SHAs.

## 2026-11-09: Hardening the dev tooling (repo-review, pre-commit, Ruff)

- Problem: `sp-repo-review` flagged 24 gaps (pytest strictness, mypy checks, missing hooks, no task runner).
- Fix: strict pytest (`strict`, `filterwarnings = error`), extra mypy checks (`warn_unreachable`,
  `ignore-without-code`, `redundant-expr`, `truthy-bool`), expanded Ruff rules, nox task runner,
  pre-commit with official hook repos. Checks that don't apply are ignored *with a written reason*
  in `[tool.repo-review]` instead of silently skipped.
- Bugs found along the way:
  - My `workflow_dispatch` edit indented `push`/`pull_request`/`schedule` *under* it, which silently
    deleted those triggers. YAML indentation is structure, so I verify by parsing, not by eye.
  - A copy-paste left a duplicate pre-commit block: the codespell URL with Ruff's `rev`, so pre-commit
    tried to check out `v0.17.4` in the wrong repo. The error named the tag, not the repo.
  - `--fix-lf` instead of `--fix=lf` in the line-ending hook.
  - Ruff caught a stray `w` (`w"pytest"`) in `noxfile.py`, a syntax error before it ever ran.
- Lesson: linters and hooks pay for themselves immediately; read error messages for *which* thing failed, not just *what*.

## 2026-11-09: Windows line endings

- Problem: `git diff` showed whole files changed (e.g. 2,450 lines in `uv.lock`) when the real edits were tiny.
  Pre-commit also rolled back its own fixes because they collided with unstaged changes.
- Cause: files saved with CRLF on Windows vs LF in the repo; the `uv run` mypy hook was also rewriting `uv.lock`.
- Fix: `.gitattributes` (`* text=auto eol=lf`) + `git add --renormalize .`; VS Code set to LF;
  mypy hook changed to `uv run --locked mypy` so it fails loudly instead of editing the lock file;
  always stage before running hooks.
- Lesson: `git diff --ignore-cr-at-eol` shows the real change; normalize line endings on day one.

## 2026-11-09: Pinning GitHub Actions to commit SHAs

- Problem: zizmor reported 10 `unpinned-uses` errors (actions referenced by tags like `@v4`) and 2
  `dependabot-cooldown` warnings.
- Why it matters: tags can be moved. In March 2026 attackers force-pushed 75 tags of `trivy-action`
  to malicious commits that stole CI secrets while scans still looked normal.
- Fix: pinned every action to a full commit SHA with the version as a comment (Dependabot updates both),
  stayed on the majors I'd tested (checkout v4.4.0, setup-uv v6.8.0, gitleaks-action v2.3.9) and let
  Dependabot propose newer majors separately. Added a 7-day Dependabot `cooldown` so brand-new releases
  (when compromises usually surface) aren't pulled in immediately. Removed `continue-on-error` from the
  zizmor job so it now blocks merges.
- Lesson: the scanner is part of the attack surface too; verify hashes against the release page, don't trust them blindly.

## 2026-12-10: Proving the workflow audit blocks bad changes

- Test: on a `test-pr` branch I changed one action back to an unpinned tag (`actions/checkout@v4`).
- Result: zizmor flagged it and the Security workflow failed on the PR, so the control works.
- Lesson: a security check you haven't seen fail is an assumption, not a control.

## 2026-12-10: Vulnerable dependency caught by pip-audit

- Problem: the weekly Security run's `pip-audit` job reported a known vulnerability in `filelock` 4.2.9,
  a transitive dependency (I never added it directly).
- Fix: upgraded it in the lock file to 4.4.2 (`uv lock --upgrade-package filelock`), confirmed pip-audit
  passed, merged via PR #4.
- Lesson: this is why the security workflow runs on a schedule. New CVEs appear even when my code doesn't
  change, and transitive dependencies need watching too.

## 2026-12-10: gitleaks failing on pull requests

- Problem: the gitleaks job failed on pull requests while working on pushes to `main`.
- Cause: on PRs, gitleaks-action reads the PR's commits through the GitHub API, which needs
  `pull-requests: read`; the workflow only grants `contents: read` (least privilege).
- Fix: added a job-level `permissions` block (`contents: read`, `pull-requests: read`) to just that job,
  merged via PR #5. The rest of the workflow stays read-only.
- Lesson: start from least privilege and add exactly the permission a job proves it needs, scoped to that job.

<!-- Template:
## YYYY-MM-DD: Title
- Problem:
- Tried:
- Fix:
- Lesson:
-->
