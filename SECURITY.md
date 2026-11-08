# Security Policy

BobBot is a personal project, but security reports are welcome.

## Reporting a vulnerability

Please don't open a public issue. Use GitHub's **private vulnerability reporting**
(Security tab → "Report a vulnerability") with steps to reproduce.

## Scope

In scope: escaping a zone (private data reaching an external tool or the network),
bypassing the zone/taint policy, path traversal or auth bypass in BobBot's MCP servers,
and secrets exposure. See `docs/threat-model.md` for what BobBot does and doesn't defend against.
