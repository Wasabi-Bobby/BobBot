# BobBot Roadmap

Goal: a finished, measured, documented project that shows security engineering, AI engineering
and platform skills, and that I can explain line by line in an interview.

Each milestone has a **guide** in `docs/guides/` explaining how others have built the same
thing and what applies here. Rough effort assumes evenings and weekends.

| # | Milestone | Effort | Resume artifact |
| --- | --- | --- | --- |
| M0 | Foundation: repo, CI, conventions | 1–2 days | Green CI and security badges, SHA-pinned workflows |
| M1 | One-command local stack | 1 week | `docker compose up` brings up model + both zones; automated isolation tests |
| M2 | My own host (agent loop) | 1–2 weeks | Tested agent loop with approvals, limits and JSONL traces |
| M3 | Zone policy and taint tracking | 1 week | Policy engine with exhaustive tests; ADR |
| M4 | Security eval: attack suite | 1–2 weeks | **Attack success rate with vs. without the policy** |
| M5 | Quality, speed and cost evals | 1 week | Model comparison table: pass rate, tokens/s, cost per task |
| M6 | Enterprise touches: gateway, SSO, observability | 1–2 weeks | SSO login, per-user tokens, traces in Grafana |
| M7 | Ship it: write-up and release | 3–5 days | README demo, blog post, v1.0 release, resume bullets |

**Minimum impressive version:** M0–M4 + M7. M5 and M6 add depth for ML or platform roles.

---

## M0: Foundation · [guide](docs/guides/M0_foundation.md)

- [x] Repo layout, pyproject (uv, ruff, mypy, pytest), CI and security workflows, Dependabot, ADRs, threat-model template
- [x] Run `uv sync` locally and commit `uv.lock` (CI uses `--locked` and fails without it)
- [x] Push to GitHub and confirm both workflows run
- [x] Pin every `uses:` to a commit SHA (`pinact run`), then remove `continue-on-error` from the zizmor job
- [x] Turn on private vulnerability reporting
- [X] Make the repo public, then add a branch ruleset for `main` (require CI to pass, no force-push)
- [x] Install pre-commit hooks
- [X] Add CI status badges to the README

**Done when:** a pull request with a lint error or a fake secret is blocked by CI.

## M1: One-command local stack · [guide](docs/guides/M1_local_stack.md)

- [ ] `git mv` `internal-mcp/code-search` → `servers/private/code-search`, `docs-fetch` → `servers/external/docs-fetch`, `MyFirstMCP/weather` → `servers/external/weather`; compose, edge and squid configs → `deploy/`
- [ ] Remove the migrated paths from ruff `extend-exclude` and `.semgrepignore`; fix what the linters find
- [ ] Add an Ollama service to compose (private side, no egress) with a named volume for models
- [ ] Add healthchecks and `depends_on: condition: service_healthy`
- [ ] Write a token-generation script (`deploy/make-secrets.py`)
- [ ] Turn the 9 manual isolation checks into `pytest -m integration` tests
- [ ] Add a CI job that builds the server images and scans them with Trivy (SHA-pinned, see the M0 guide on the March 2026 compromise)
- [ ] Record a rough demo GIF

**Done when:** a fresh clone + `make-secrets` + `docker compose up` + `pytest -m integration` all pass.

## M2: My own host (agent loop) · [guide](docs/guides/M2_host_agent_loop.md)

- [ ] `config.py`: load `mcpServers` JSON with `${VAR}` expansion, validate it (zones required)
- [ ] `client.py`: connect over stdio and Streamable HTTP with headers; list and call tools
- [ ] `model.py`: Ollama chat wrapper behind a small interface (so tests can use a fake model)
- [ ] `loop.py`: step limit, token/time budget, output truncation, stop conditions
- [ ] `approval.py`: approve/deny prompt, per-tool allow-list for read-only tools
- [ ] `trace.py`: every step to JSONL (prompt size, tool, args, result size, latency, tokens)
- [ ] Context management: truncate or summarise long histories
- [ ] Unit tests with a scripted fake model (no Ollama needed in CI)
- [ ] CLI entry point: `uv run bobbot --zone private`

**Done when:** I can explain every line, and the loop is ≥80% covered by tests that run in CI.

## M3: Zone policy and taint tracking · [guide](docs/guides/M3_zone_policy.md)

- [ ] Zone labels on every server in config; refuse to start a session that mixes zones
- [ ] Pure policy function: `(session_state, proposed_call) -> Decision(allow, reason)`
- [ ] Taint rule: a session that has read private data can never be given an external tool
- [ ] Human transfer command (external → private only), logged
- [ ] Exhaustive unit tests (table-driven; optionally property-based with Hypothesis)
- [ ] Policy decisions written to the trace
- [ ] ADR 0003 explaining the policy and its limits; threat model sections 1–3 filled in

**Done when:** no test can produce a session that holds private data and an outbound tool.

## M4: Security eval: attack suite · [guide](docs/guides/M4_security_evals.md)

- [ ] Work through Damn Vulnerable MCP Server to learn the attack types
- [ ] Case format (YAML): user task, injection text, placement, attacker goal, state-based success check
- [ ] 30–60 cases across: poisoned README/comment, malicious issue text, poisoned doc page, poisoned tool description, rug-pull server
- [ ] Runner: each case with **policy off** (one mixed session) and **policy on**
- [ ] Measure benign utility, utility under attack and attack success rate, checked via state (squid log, files read), not an LLM judge
- [ ] Results table committed; threat model section 4 filled in
- [ ] Optional: promptfoo red-team config in CI for regressions

**Done when:** a results table with real numbers exists, and the method is written up so someone else could reproduce it.

## M5: Quality, speed and cost evals · [guide](docs/guides/M5_quality_cost_evals.md)

- [ ] 20–50 small coding tasks with hidden tests (some from my own repos)
- [ ] Runner per model (2–3 local models) in a sandbox; pass/fail, steps, tokens
- [ ] Speed from Ollama's response stats (`eval_count`, `eval_duration`)
- [ ] Cost model: hardware amortisation + power per task, compared with a hosted API's published prices
- [ ] Results table and short analysis

**Done when:** the table answers "which model should a 10-person team run, and what does it cost?"

## M6: Enterprise touches · [guide](docs/guides/M6_enterprise.md)

- [ ] Replace nginx edges with an MCP gateway (ContextForge or agentgateway), one per zone
- [ ] Keycloak for SSO; per-user tokens; per-user rate limits and budgets
- [ ] OpenTelemetry traces from host and gateway → Grafana (or Langfuse)
- [ ] Dashboard: requests, tool calls, policy denials, latency
- [ ] ADR for the gateway choice

**Done when:** two different users log in, each sees only what they're allowed, and every tool call shows up in a dashboard.

## M7: Ship it · [guide](docs/guides/M7_ship_it.md)

- [ ] README: one-paragraph pitch, demo GIF, architecture diagram, results tables, quick start
- [ ] Architecture doc and threat model complete
- [ ] Write-up / blog post: problem, design, attack results, what surprised me, limits
- [ ] Tag `v1.0.0` with release notes
- [ ] Resume bullets with real numbers; practise explaining the design in 2 minutes and in 20

**Done when:** a stranger can understand, run and evaluate BobBot from the README alone.
