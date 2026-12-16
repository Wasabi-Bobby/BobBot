# BobBot

[![CI](https://github.com/Wasabi-Bobby/BobBot/actions/workflows/ci.yml/badge.svg)](https://github.com/Wasabi-Bobby/BobBot/actions/workflows/ci.yml)
[![Security](https://github.com/Wasabi-Bobby/BobBot/actions/workflows/security.yml/badge.svg)](https://github.com/Wasabi-Bobby/BobBot/actions/workflows/security.yml)

A self-hosted AI coding assistant where **source code never leaves the network**.
BobBot runs a local model, gives it tools through MCP servers split into isolated
zones, and enforces a policy so prompt injection can't exfiltrate code.

> **Status:** early development, see [ROADMAP.md](ROADMAP.md).
> <!-- Add the demo GIF here in M1/M7. -->

## Why

Coding agents read untrusted text (READMEs, issues, web pages) and can run tools.
If one session also holds private code and a way to reach the internet, a hidden
instruction can leak that code. BobBot removes that combination by design:

- **Private zone:** tools that read code have no network route out.
- **External zone:** tools that need the internet hold nothing private and go through an allow-list.
- **Policy:** each session is bound to one zone; once it has seen private data it can never get an external tool.

See [docs/architecture.md](docs/architecture.md) and [ADR 0002](docs/decisions/0002-two-zone-mcp-isolation.md).

## Repository layout

```text
src/bobbot/        host (agent loop) and policy: the core you write
servers/           MCP servers, grouped by zone
deploy/            docker compose stack, proxies, secrets (gitignored)
evals/             security attack suite and coding/cost benchmarks
tests/             unit and integration tests
docs/              architecture, threat model, decisions (ADRs), guides, dev log
```

## Development

Requires [uv](https://docs.astral.sh/uv/) and, for the full stack, Docker Desktop and Ollama.

```powershell
uv sync                                    # create .venv and install everything
uv run ruff check . ; uv run ruff format . # lint and format
uv run mypy                                # type-check
uv run pytest                              # tests
uv run --with pre-commit pre-commit install  # run checks before every commit
```

CI runs the same checks plus security scans (gitleaks, semgrep, pip-audit, zizmor) on every push.

## License

MIT
