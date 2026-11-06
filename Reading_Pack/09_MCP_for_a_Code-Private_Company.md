# MCP for a Code-Private Company

Nov 3, 2026 · @Bob

MCP is safe for a company that must keep its code private only when the model runs locally, servers are vetted and sandboxed, and outbound traffic is blocked. The protocol is manageable; the real exposure comes from where the model runs and which servers you allow.

## What MCP is

The Model Context Protocol is an open standard, released by Anthropic in November 2024, for connecting AI models to outside tools and data. It replaces custom per-tool integrations with one shared interface. Most major AI vendors, IDEs and agent tools now support it.

| Part | Role |
| --- | --- |
| Host / client | The AI app: an IDE extension, desktop chat app or custom agent |
| Server | A small program that wraps one system (repo, database, Slack) |
| Tools | Actions the model can call, such as `run_query` |
| Resources | Data the model can read, such as files or records |
| Prompts | Reusable templates a server offers |
| Transport | JSON-RPC over stdio (local process) or HTTP (remote server) |

How a call flows:

1. The user asks a question.
2. The client sends it to the model with each tool's name and description.
3. The model chooses a tool; the client forwards the call to that server.
4. The server runs it and returns the result.
5. The result goes back into the model's context, and the model answers or calls another tool.

The key point: anything an MCP server returns becomes part of the prompt sent to the model.

## Pros and cons

| Pros | Cons (non-security) |
| --- | --- |
| Write an integration once; it works with any compatible client | Every tool description uses context, raising cost and confusing tool choice |
| Large ecosystem of ready-made servers | Community server quality varies widely |
| Lets agents act across systems, not just chat | The spec is still changing; the 2026-07-28 overhaul means migration work |
| Integration logic and credentials live in the server | Non-deterministic model behavior makes debugging and auditing harder |
| Can run fully local with stdio servers and a self-hosted model | Local models are generally weaker at multi-step tool use |
| 2026-07-28 spec mandates OAuth 2.1 and drops some older protocol risks | That spec also adds new attack surfaces (see below) |

## Security risks for a codebase

The biggest exposure is not MCP itself: every file the agent reads goes to wherever the model runs. A cloud model means your code leaves the building; a local model means it does not.

| Risk | What goes wrong | Mitigation |
| --- | --- | --- |
| Model host | Code read by the agent is sent to the model provider | Self-hosted model, or an enterprise agreement with zero retention and no training |
| Prompt injection and tool poisoning | Hidden instructions in a README, issue, web page or tool description steer the agent | Never give one session private data, untrusted content and an outbound channel together |
| Local servers run with user permissions | A malicious stdio server can read SSH keys, `.env` files and the whole disk | Sandbox servers; review source before approving |
| Supply chain | 30+ MCP CVEs were filed in Jan–Feb 2026; CVE-2025-6514 in mcp-remote hit a package with 437,000+ downloads | Pin versions or image digests; build from reviewed source |
| Typosquatting | Look-alike server or tool names trick the agent into calling a harmful tool | Internal allowlist of approved servers |
| Shadow MCP servers | Developers add unvetted servers to their IDE config | Allowlisting, discovery and a standard config |
| Token and secret exposure | Long-lived or over-scoped tokens leak through logs or injection | Read-only, repo-scoped, short-lived tokens |
| Remote servers | A hosted server receives whatever you query it with | Prefer local or self-hosted servers |
| 2026-07-28 spec surfaces | Tampered client-held state, header/body mismatches, XSS in MCP Apps | Treat client state as untrusted; verify cryptographically |

The dangerous combination has three parts: access to private data, exposure to untrusted content, and any way to send data out. Remove any one and injection-driven exfiltration fails.

Further controls: keep approval prompts on for writes and external actions; put an API gateway with logging in front of MCP servers; use the OWASP MCP Top 10 as an internal checklist.

## A fully local MCP stack

Everything inside the dashed boundary runs on company hardware, and outbound traffic is blocked at the firewall.

&#91;embedded content: local MCP stack · host, model, three servers, blocked egress\]

How a request runs:

1. The developer asks a question in the host app.
2. The host sends it, with the available tools, to the model on a local server.
3. The model calls a tool, such as `search_files` on the filesystem server.
4. The host runs that server as a local child process over stdio; no network is involved.
5. The server returns results; the model reads them and answers.

Blocking egress breaks the three-part combination: even a poisoned file or compromised server has nowhere to send data.

## Locking down a filesystem MCP server

Minimum setup: a read-only mount of a sanitized mirror, no network, a pinned image and approvals on. Layer the controls so one failure is contained by the others.

1. **Expose only what it needs.** Point it at one project folder. Better, give it a clean copy of committed files only:

```bash
git -C ~/code/app archive HEAD | tar -x -C /srv/mcp-mirror/app
gitleaks dir /srv/mcp-mirror/app   # confirm no secrets made it in
```

2. **Make it read-only.** Use a read-only mount, and deny `write_file`, `edit_file` and `move_file` in the client's permission settings.
3. **Run it in a sandbox with no network:**

```bash
docker run -i --rm \
  --network none \
  --read-only \
  --user 1000:1000 \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  --memory 512m --pids-limit 100 \
  -v /srv/mcp-mirror/app:/projects/app:ro \
  mcp/filesystem /projects/app
```

| Flag | What it blocks |
| --- | --- |
| `--network none` | Any outbound connection, so no exfiltration |
| `:ro` mount + `--read-only` | Writing to your code or the container |
| `--user`, `--cap-drop ALL`, `no-new-privileges` | Running as root and privilege escalation |
| Memory and pids limits | Runaway or denial-of-service behavior |

4. **Control the supply chain.** Build the image from reviewed source or pin its digest (`mcp/filesystem@sha256:…`). Never use unpinned `npx -y` in production configs.
5. **Keep a human in the loop.** Leave approval prompts on; never blanket auto-approve.
6. **Don't combine it with outbound tools.** No web-fetch, Slack or email servers in the same session.
7. **Log tool calls.** Record tool, path and time through host logs or a logging proxy.

## Host apps that work with local models

Cline or Continue on Ollama or LM Studio is the most practical setup for developers working in the codebase.

| Host | Where it runs | Local model backend | Notes |
| --- | --- | --- | --- |
| [Cline](https://daehnhardt.com/blog/2026/06/04/local-ai-agents-cline-ollama-mcp/) | VS Code extension | Ollama or LM Studio (OpenAI-compatible API) | Open source; approval before every command or file change; Plan/Act modes. Roo Code is a similar fork |
| [Continue](https://docs.continue.dev/guides/ollama-guide) | VS Code and JetBrains | Ollama (auto-detects installed models) | MCP servers in `~/.continue/config.yaml`, used in Agent mode |
| [LM Studio](https://www.lmstudio.ai/blog/mcp) | Desktop app | Built in (llama.cpp, MLX) | MCP since 0.3.17; Cursor-style `mcp.json`; separate process per server; API at `localhost:1234` |
| [ollmcp](https://dev.co/ai/mcp/mcp-client-for-ollama) | Terminal | Ollama | Tools, prompts, resources, agent mode; approval per tool call; keep cloud options off |

Also worth evaluating, against current docs: Open WebUI, Goose, and VS Code Copilot agent mode pointed at Ollama. Claude Desktop, Claude Code and Cursor are built around cloud models and don't meet a code-never-leaves requirement.

Before rollout:

- Turn off telemetry, sync and cloud model options; rely on the egress firewall as the real guarantee.
- Pick a model with strong native tool calling and test it on real tasks.
- Ship one vetted, standard config with the locked-down servers.

## Recommendation

Go fully local: a self-hosted model, vetted in-house MCP servers in sandboxes, and egress blocked at the firewall. That setup is very defensible. Cloud models combined with community servers that developers install freely are not.

- [ ] Choose the local model host (Ollama or LM Studio) and test tool calling on real tasks
- [ ] Pick the developer host app (Cline or Continue)
- [ ] Build the sanitized mirror and sandboxed filesystem server
- [ ] Block outbound traffic from developer and agent environments
- [ ] Publish a standard config and an approved-server allowlist

## Sources

- [CoSAI MCP white paper takeaways – Adversa AI](https://adversa.ai/blog/mcp-security-whitepaper-2026-cosai-top-insights/)
- [New MCP spec opens fresh attack surfaces – SiliconANGLE](https://siliconangle.com/2026/06/25/new-mcp-specification-kills-old-risks-opens-fresh-attack-surfaces-akamai-finds/)
- [MCP overhaul security challenges – SC Media](https://www.scworld.com/brief/model-context-protocol-overhaul-introduces-new-security-challenges-for-developers)
- [OWASP MCP Top 10 guide – Cycode](https://cycode.com/blog/owasp-mcp-top-10/)
- [RSAC 2026: MCP as AI's riskiest execution layer – IANS](https://www.iansresearch.com/resources/all-blogs/post/security-blog/2026/04/19/rsac-2026--why-model-context-protocol-is-becoming-ai-s-riskiest-execution-layer)
- [11 Critical Security Risks in MCP – DEV Community](https://dev.to/jayavelubalaji/the-hidden-dangers-of-ai-agents-11-critical-security-risks-in-model-context-protocol-mcp-2hi5)
- [MCP in LM Studio – LM Studio blog](https://www.lmstudio.ai/blog/mcp)
- [Ollama guide – Continue docs](https://docs.continue.dev/guides/ollama-guide)
- [Local AI Agents with Cline, Ollama, and MCP](https://daehnhardt.com/blog/2026/06/04/local-ai-agents-cline-ollama-mcp/)
- [mcp-client-for-ollama – DEV.co](https://dev.co/ai/mcp/mcp-client-for-ollama)
