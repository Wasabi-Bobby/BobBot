# Architecture

*Fill this in as you build. Keep it short and keep the diagram current.*

## Overview

<!-- One paragraph: what BobBot is and the core guarantee (code never leaves the network). -->

## Components

| Component | Responsibility | Tech | Zone |
|---|---|---|---|
| Host (agent loop) | Talks to the model, enforces policy, runs tools | Python (`src/bobbot/host`) | n/a |
| Policy | Zone binding and taint rules | Python (`src/bobbot/policy`) | n/a |
| Model server | Local LLM inference | Ollama | private side, no egress |
| code-search MCP | Read-only repo tools | Python, Docker | private |
| docs-fetch MCP | Allow-listed doc lookups | Python, Docker | external |
| Egress proxy | Domain allow-list for the external zone | Squid | external |
| Edge proxies / gateway | One authenticated front door per zone | nginx → ContextForge/agentgateway (M6) | both |

## Request flow

<!-- Numbered steps from "user types a request" to "answer shown", including the approval step. -->

## Diagram

<!-- Mermaid renders on GitHub. Start from the README in internal-mcp/ and update as it changes. -->

```mermaid
flowchart LR
    U[Developer] --> H[Host + policy]
    H --> M[Ollama]
    H -->|private session| EP[edge-private] --> CS[code-search]
    H -->|external session| EE[edge-external] --> DF[docs-fetch] --> SQ[squid] --> NET((allow-listed sites))
```

## Key decisions

See `docs/decisions/`.
