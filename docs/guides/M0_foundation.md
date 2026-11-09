# M0 Guide: Foundation (Repo, CI, Conventions)

**What you're building:** a repo where every push is automatically linted, type-checked,
tested and scanned, so quality and security are visible from the first commit.

Most of the skeleton is in place. Your M0 work is to get CI green, harden the workflows and
learn why each piece exists, because interviewers ask about exactly these habits.

---

## How others do it

### uv: projects, lockfiles and GitHub Actions · [docs.astral.sh/uv](https://docs.astral.sh/uv/guides/projects/) · [uv in GitHub Actions](https://docs.astral.sh/uv/guides/integration/github/)

**What they do:** uv manages Python versions, virtual environments and a cross-platform
lockfile (`uv.lock`). `uv sync --locked` installs exactly what's locked and fails if
`pyproject.toml` and the lock disagree. `astral-sh/setup-uv` installs uv in CI with caching.
**Apply to BobBot:** run `uv sync` once locally and commit `uv.lock`. CI uses `--locked`, so
any dependency change has to go through a reviewed lockfile update, and Dependabot (`uv`
ecosystem) opens those PRs for you. The `[dependency-groups] dev` group holds tools that
never ship.

### Scientific Python Development Guide · [learn.scientific-python.org/development](https://learn.scientific-python.org/development/)

**What they do:** a community-maintained "this is how a modern Python repo should look"
guide: `src/` layout, `pyproject.toml`-only config, pre-commit, ruff, mypy, pytest, GitHub
Actions. Their `repo-review` tool checks a repo against these rules.
**Apply to BobBot:** the skeleton already follows the `src/` layout (it stops tests
accidentally importing un-installed code). Skim the "Style" and "Testing" pages. Optional:
run `uvx "sp-repo-review[cli]" .` (quotes needed in PowerShell) and fix what it flags.

### Ruff and mypy · [docs.astral.sh/ruff](https://docs.astral.sh/ruff/) · [mypy docs](https://mypy.readthedocs.io/)

**What they do:** ruff replaces flake8/isort/black/bandit-style checks in one fast tool.
mypy `strict` mode enforces type hints everywhere.
**Apply to BobBot:** `pyproject.toml` enables rule sets `E,F,I,B,UP,S`. **`S` is the
Bandit security rules.** When you migrate the servers in M1 you'll hit `S104` (binding to
`0.0.0.0`). That one is intentional inside a container, so suppress it on that line with
`# noqa: S104  # container-internal; only reachable via the zone network` rather than
turning the rule off. Writing that justification is what reviewers look for.

### GitHub: Security hardening for GitHub Actions · [docs.github.com](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)

**What they say:** use least-privilege `permissions:`, pin third-party actions to a full
commit SHA, never interpolate untrusted input (PR titles, branch names) directly into
`run:` scripts, and be very careful with `pull_request_target`.
**Apply to BobBot:** both workflows already set `permissions: contents: read` and
`persist-credentials: false`. Your task is SHA pinning (next section).

### Case study: the Trivy GitHub Actions compromise (March 2026) · [Snyk write-up](https://snyk.io/articles/trivy-github-actions-supply-chain-compromise/)

**What happened:** attackers stole a token through a vulnerable `pull_request_target`
workflow, then force-pushed 75 of 76 version tags of `aquasecurity/trivy-action` to
malicious commits, plus a backdoored Trivy release (v0.69.4). Anyone using
`trivy-action@<tag>` ran code that stole CI secrets, while their scans still looked normal.
**Apply to BobBot:** this is why every `uses:` must be a SHA, and why the security scanner
itself is part of your attack surface. Put it in your devlog. It's a great interview story
("I pin actions by SHA. Here's the incident that shows why.").

### pinact and zizmor · [pinact](https://github.com/suzuki-shunsuke/pinact) · [zizmor docs](https://docs.zizmor.sh/)

**What they do:** `pinact run` rewrites `uses: org/action@v4` to `uses: org/action@<sha>  # v4.x.y`.
zizmor statically audits workflows for unpinned actions, template injection, excessive
permissions, credential persistence and dangerous triggers.
**Apply to BobBot:** install pinact (`winget`/Go/release binary) and run it on
`.github/workflows/`. Push, check that zizmor's job is clean, then delete
`continue-on-error: true` from it so it blocks merges from then on.

### Secret, code and dependency scanning · [gitleaks](https://github.com/gitleaks/gitleaks) · [Semgrep](https://semgrep.dev/docs/) · [pip-audit](https://github.com/pypa/pip-audit)

**What they do:** gitleaks finds secrets in the full git history. Semgrep matches insecure
code patterns (rule packs `p/python`, `p/secrets`). pip-audit checks installed packages
against known vulnerabilities.
**Apply to BobBot:** already wired into `security.yml`. Test it: on a throwaway branch,
commit a fake key like `AWS_SECRET_ACCESS_KEY=AKIA...` and open a PR. gitleaks should fail
it. That proves the control works, and it's M0's "done when".

### OpenSSF Scorecard · [github.com/ossf/scorecard](https://github.com/ossf/scorecard)

**What they do:** score a repo on supply-chain practices (pinned dependencies, branch
protection, token permissions, SAST, security policy).
**Apply to BobBot:** optional but a nice badge. After M0, run Scorecard (as an action or
CLI) and aim for a high score. Most checks map to M0 tasks.

### Architecture Decision Records · [adr.github.io](https://adr.github.io/) · [Michael Nygard's original post](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)

**What they do:** one short markdown file per significant decision: context, options,
decision, consequences. Never edited after acceptance, only superseded.
**Apply to BobBot:** ADRs 0001 and 0002 are written. Add one whenever you choose between
real alternatives (Ollama vs vLLM, nginx vs gateway). In interviews, "here's the ADR" beats
"I think we picked it because…".

---

## Order of work

1. `uv sync` → commit `uv.lock` → push → watch CI run.
2. Fix anything red.
3. `pinact run` → push → remove `continue-on-error` from zizmor.
4. Branch protection: Settings → Branches → require status checks "CI / Lint, type-check, test" and the security jobs; block force pushes.
5. Settings → Security → enable private vulnerability reporting, Dependabot alerts and secret scanning.
6. `uv run --with pre-commit pre-commit install`.
7. Add badges: `![CI](https://github.com/<you>/<repo>/actions/workflows/ci.yml/badge.svg)`.

## Pitfalls

- CI fails on `uv sync --locked` → you didn't commit `uv.lock`, or changed deps without re-locking.
- `mypy` strict on an empty package is fine; it gets real in M2. Add type hints as you write, not afterwards.
- Don't put real secrets in GitHub Actions secrets for this project. It doesn't need any yet.
