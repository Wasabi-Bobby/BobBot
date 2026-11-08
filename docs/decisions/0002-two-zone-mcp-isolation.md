# 0002: Separate MCP tools into private and external zones

- **Status:** Accepted
- **Date:** 2026-11-06

## Context

Source code must never leave the network. A coding agent that can read private code,
reads untrusted content (READMEs, issues, web pages), and can reach the internet has all
three parts of the "lethal trifecta": a prompt injection can make it exfiltrate code.

## Options considered

1. **One tool set, rely on prompts and guard models.** Simple, but injection defences
   inside the model are probabilistic and bypassable.
2. **No external tools at all.** Safest, but loses documentation lookups.
3. **Two zones with no path between them.** Private tools on a Docker `internal` network
   with no egress; external tools behind an allow-listing egress proxy; each session bound
   to one zone.

## Decision

Option 3. Isolation is enforced by the network (no route between zones or from the private
zone to the internet) and by the host (one zone per session, taint tracking).
Information moves external → private only through a logged human transfer.

## Consequences

- An injection in the private zone has no way out; one in the external zone has nothing private to steal.
- Two front doors, two tokens, two host configs to manage.
- Tasks needing both zones at once require a human hand-off, a deliberate trade-off.
- Must be proven by tests (isolation checks, attack suite), not assumed.
