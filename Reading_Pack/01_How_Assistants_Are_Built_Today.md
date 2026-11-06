# 01: How AI Assistants (Especially Coding Assistants) Are Built Today

## 1. The layers

| Layer | What it is | Typical choices in 2026 |
|---|---|---|
| **Model** | The LLM, usually an instruction-tuned and RL-tuned "chat/agent" model with a thinking mode | Hosted: Claude, GPT, Gemini. Open-weight: Qwen3.x, DeepSeek-V4.x, GLM-5.x, Kimi K-series, MiniMax, Mistral/Devstral, NVIDIA Nemotron, Meta |
| **Inference server** | Runs the model, batches requests, exposes an OpenAI-compatible API | vLLM, SGLang, llama.cpp / Ollama (small scale), TensorRT-LLM, NVIDIA Dynamo, llm-d (Kubernetes) |
| **Gateway** | One front door: auth, keys, quotas, routing between models, logging | LiteLLM proxy, Envoy AI Gateway, Kong AI Gateway, or a custom FastAPI service |
| **Harness / agent loop** | The program that sends prompts, parses tool calls, runs tools, feeds results back, and decides when it's done | Claude Code, OpenAI Codex CLI (open source), OpenHands (open source), Cline, Continue, Aider, Goose, opencode |
| **Tools** | Functions the model can call | read/write/edit file, grep/glob, shell, run tests, git, web fetch, code search, LSP diagnostics |
| **Tool protocol** | A standard way to plug tools in | **MCP** (Model Context Protocol), plus function-calling JSON schemas |
| **Context / memory** | What goes into each request | system prompt, project rules file (e.g. `AGENTS.md`/`CLAUDE.md`), retrieved code, conversation history, summaries/compaction |
| **Execution sandbox** | Where the agent's commands run | Docker/Podman with no network, gVisor, Firecracker microVMs, dev containers |
| **Observability and evals** | Traces, cost, quality regression | Langfuse, Arize Phoenix, OpenTelemetry GenAI conventions, Prometheus/Grafana, plus your own eval suite |

## 2. The agent loop

```
loop:
  response = model(system_prompt + tools_schema + history)
  if response has tool_calls:
      for call in tool_calls:
          check permission (allow-list / ask user / deny)
          result = run_tool_in_sandbox(call)
          history += [call, truncate(result)]
  else:
      return response   # the final answer or "done"
  if tokens_used > budget or steps > max_steps: stop
  if history too long: compact (summarize old turns)
```

Design ideas that matter:

- **Simple beats clever.** Anthropic's "Building effective agents" argues for plain loops and workflows (prompt chaining, routing, orchestrator-workers, evaluator-optimizer) before multi-agent frameworks.
- **Agentic search beats a big vector index for code.** Many top coding agents let the model `grep`/`glob`/read files itself rather than relying only on embedding-based retrieval. A vector index still helps for very large monorepos and docs.
- **Tool design is prompt design.** Clear names, tight descriptions, useful error messages and truncated outputs are the difference between an agent that works and one that loops.
- **Context engineering.** Keep the context small and relevant; compact or summarize long sessions; give the model a project rules file; use sub-agents with their own fresh context for side quests (searching, reviewing).
- **Permissions.** Read-only by default; ask before writes or shell; allow-list safe commands; never give the agent production credentials.
- **Verification.** The agent should run tests, linters and type checkers and look at the results. This is the biggest reliability lever.

## 3. Interaction surfaces

- **Autocomplete (FIM, fill-in-the-middle):** a small fast model (1–8B) for inline suggestions. Latency matters most (<300 ms).
- **Chat in the IDE:** explain, refactor, write tests.
- **Agent mode:** multi-step tasks that edit many files, run commands and loop until tests pass. This is the dominant mode now.
- **Background / async agents:** run on a server from a ticket or PR comment, open a PR when done (Codex cloud, Claude Code on the web, GitHub Copilot coding agent, OpenHands). These need the strongest sandboxing.
- **Code review bots:** comment on PRs.

For 10–100 users you'd normally serve **two models**: a big "agent" model and a small "autocomplete" model.

## 4. Build vs. adopt

You almost certainly shouldn't write a harness from zero first. Options:

1. **Adopt an open-source harness and point it at your own model endpoint.** OpenHands, Cline, Continue, Aider, opencode and Codex CLI all speak OpenAI-compatible APIs, so you can test against vLLM on day one.
2. **Fork or extend** one of them with your tools (MCP servers for your repos, tickets, docs).
3. **Write your own** later, once evals show where the off-the-shelf loop fails. The loop itself is a few hundred lines; the hard work is tools, permissions, compaction and evals.

## 5. Read these (in order)

1. **Anthropic: Building effective agents** (Dec 2024). The clearest short explanation of workflows vs. agents. https://www.anthropic.com/engineering/building-effective-agents
2. **Anthropic: Effective context engineering for AI agents** (2025). https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
3. **Anthropic: Writing effective tools for agents** (2025). https://www.anthropic.com/engineering/writing-tools-for-agents
4. **Model Context Protocol: spec and docs.** https://modelcontextprotocol.io
5. **OpenAI Codex CLI source code.** Read a real production harness. https://github.com/openai/codex
6. **OpenHands (open-source coding agent platform).** https://github.com/All-Hands-AI/OpenHands
7. **Aider docs.** Good material on edit formats and repo maps. https://aider.chat/docs/
8. **Claude Code docs.** Good reference for features users now expect (permissions, hooks, sub-agents, MCP, rules files). https://docs.claude.com/en/docs/claude-code/overview
9. **AGENTS.md: the cross-tool project rules file convention.** https://agents.md
10. **Chip Huyen: *AI Engineering* (O'Reilly, 2025).** The best single book on building on top of foundation models: evals, RAG, agents, serving and cost.
11. **SWE-bench / SWE-bench Verified** (how coding agents are measured): https://www.swebench.com. **Terminal-Bench:** https://www.tbench.ai
12. **Simon Willison's blog.** Practical, skeptical day-to-day coverage of LLM tooling. https://simonwillison.net
