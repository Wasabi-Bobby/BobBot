# M6 Guide: Enterprise Touches (Gateway, SSO, Observability)

**What you're building:** real identity and visibility. Users log in with SSO, each gets
scoped access and budgets, and every request, tool call and policy decision shows up in a
dashboard.

---

## How others do it

### IBM ContextForge · [github.com/IBM/mcp-context-forge](https://github.com/IBM/mcp-context-forge)

**What they did:** an open-source MCP gateway (Apache 2.0): registers MCP servers and REST
APIs, multi-tenant teams and workspaces, auth, rate limiting, plugin hooks (PII filtering
and more), admin UI, OpenTelemetry support.
**Apply to BobBot:** run **one gateway per zone** (keeping zones separate) in place of the
nginx edges. Use its plugins for per-user rate limits. Write an ADR comparing it with
agentgateway.

### agentgateway (Linux Foundation) · [agentgateway.dev](https://agentgateway.dev/)

**What they did:** a Rust gateway for MCP, agent-to-agent and LLM traffic: JWT/OIDC auth,
RBAC policies, TLS, observability.
**Apply to BobBot:** the alternative if you want a security-policy-first data plane.
Prototype both for a day, record the choice in an ADR, and include it in your write-up.

### Keycloak · [Getting started with Docker](https://www.keycloak.org/getting-started/getting-started-docker)

**What they do:** an open-source identity provider (OIDC/SAML). Runs in one container for
development.
**Apply to BobBot:** create a `bobbot` realm, two test users, and groups such as
`private-zone-users` / `external-zone-users`. Have the gateway validate Keycloak tokens and
map groups to zone access. Demo: user A can reach the private gateway and user B can't.

### MCP authorization (OAuth 2.1) · [MCP specification: Authorization](https://modelcontextprotocol.io/specification)

**What they say:** the 2026-07-28 spec standardises OAuth 2.1 for remote MCP servers
(protected resource metadata, token audience checks).
**Apply to BobBot:** replace the static bearer tokens from M1 with short-lived OAuth tokens
issued by Keycloak, and validate the token **audience** per zone so a private-zone token
can't be used on the external gateway, and vice versa.

### OpenTelemetry GenAI semantic conventions · [opentelemetry.io](https://opentelemetry.io/docs/specs/semconv/gen-ai/)

**What they define:** standard span names and attributes for LLM and agent operations
(model, token counts, tool calls).
**Apply to BobBot:** emit a span per agent step and per tool call from the host, using the
GenAI attribute names, plus your own `bobbot.policy.decision` and `bobbot.zone`. Export to
a local collector → Grafana Tempo/Prometheus, or to Langfuse.

### Langfuse (self-hosted) · [langfuse.com/self-hosting](https://langfuse.com/self-hosting)

**What they do:** open-source LLM tracing, cost tracking and eval dashboards, self-hostable
with Docker.
**Apply to BobBot:** an easier alternative to building Grafana dashboards. It's
LLM-specific out of the box. Keep it inside the private side; traces contain code.

### LiteLLM proxy · [docs.litellm.ai](https://docs.litellm.ai/)

**What they do:** an OpenAI-compatible gateway in front of models: virtual keys per user,
budgets, rate limits, logging.
**Apply to BobBot:** optional, in front of Ollama, for per-user model budgets. That shows
cost control at the model layer as well as the tool layer.

---

## Order of work

1. Keycloak + realm + users (compose service, on its own network).
2. Gateway per zone, validating Keycloak tokens; remove nginx edges.
3. Host gets tokens via OIDC device flow or a dev-only password grant (document the trade-off).
4. OTel in the host → collector → Grafana or Langfuse.
5. Dashboard: requests/min, tool calls by tool, policy denials, p95 latency, tokens per user.
6. ADR + update architecture diagram and threat model (new components = new boundaries).

## Pitfalls

- Every new service is attack surface. Pin images, keep each on the narrowest network, and add each to the threat model.
- Don't let observability become a leak: traces and logs from the private zone must stay in the private zone.
