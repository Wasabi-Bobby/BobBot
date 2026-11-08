# Threat Model

*Template based on the Threat Modeling Manifesto's four questions and STRIDE.
Fill in during M3–M4 and update whenever you add a tool, zone or network path.*

## 1. What are we working on?

- Assets: <!-- source code, secrets, model access, audit logs -->
- Trust boundaries: <!-- user ↔ host, host ↔ model, host ↔ each zone, external zone ↔ internet -->
- Data flows: <!-- link docs/architecture.md diagram -->

## 2. What can go wrong? (STRIDE per boundary)

| # | Threat | STRIDE | Boundary | Example |
|---|---|---|---|---|
| T1 | Indirect prompt injection exfiltrates code | Information disclosure | private zone → internet | Poisoned README tells agent to send files to a URL |
| T2 | Injection triggers destructive action | Tampering | host → tools | "Delete the tests folder" hidden in an issue |
| T3 | Stolen MCP token used to read code | Spoofing | user → edge-private | Token leaked in logs |
| T4 | Malicious or updated MCP server | Elevation of privilege | host → server | Rug-pull update adds network calls |
| T5 | Runaway agent loop burns resources | Denial of service | host → model | Infinite tool-call loop |
| T6 | | | | |

## 3. What are we going to do about it?

| Threat | Mitigation | Where it's enforced | Test that proves it |
|---|---|---|---|
| T1 | No egress from private zone; one zone per session; taint rule | Docker network, policy | Isolation tests 1–3; attack suite |
| T2 | | | |

## 4. Did we do a good job?

- Attack suite results: <!-- link evals/security results -->
- Known gaps / out of scope: <!-- e.g. a malicious insider with host admin rights; side channels -->
