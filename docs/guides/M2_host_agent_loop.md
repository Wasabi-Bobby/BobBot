# M2 Guide: Your Own Host (Agent Loop)

**What you're building:** `src/bobbot/host/`. The program that sends your request and the
available tools to the model, asks your approval, runs tool calls through MCP, feeds results
back, and stops sensibly. Every step is recorded to a trace.

Starting point: `mcp_ollama_host.py` (about 100 lines: works, untested, one server, no
limits beyond step count). Rewrite it properly; don't just move it.

---

## How others do it

### Anthropic: Building effective agents · [anthropic.com](https://www.anthropic.com/engineering/building-effective-agents)

**What they say:** start with the simplest loop that works. An agent is "an LLM using tools
in a loop based on environment feedback". Add complexity only when evals show it's needed.
Invest in tool design and documentation.
**Apply to BobBot:** resist frameworks (LangChain etc.). A hand-written loop is more
impressive, easier to secure (the policy hook in M3 needs to sit exactly between "model
proposed a call" and "call runs") and easier to explain.

### mini-SWE-agent · [github.com/SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent)

**What they did:** the SWE-agent team's minimal agent. The agent class is about 100 lines,
uses only bash, no tool-calling API, a **linear message history that is also the
trajectory**, and runs each action as an independent `subprocess.run` (swap in
`docker exec` for sandboxing). They report >74% on SWE-bench Verified, so a small loop can
be strong.
**Apply to BobBot:** copy two ideas. (1) **History = trace:** append every message to one
list and write it to JSONL. It makes debugging, evals (M4/M5) and future fine-tuning
trivial. (2) **Swappable environment/model classes:** define small `Protocol`s for `Model`
and `ToolClient` so tests use fakes. Unlike mini-SWE-agent, BobBot uses MCP tools rather
than raw bash, because typed, scoped tools are what make the zone policy enforceable.

### mcp-client-for-ollama (ollmcp) · [PyPI](https://pypi.org/project/mcp-client-for-ollama/) · [project page](https://lobehub.com/nl/mcp/jonigl-mcp-client-for-ollama)

**What they did:** a terminal MCP host for Ollama: multiple servers (stdio and HTTP), loads
Claude-Desktop-style config, per-tool enable/disable, human-in-the-loop approval for tool
calls, thinking-mode toggle.
**Apply to BobBot:** the closest existing project to your host. Read its config loading and
approval UX, then do better on the parts it doesn't focus on: zone policy, traces, limits
and tests. In your README, say what's different, since interviewers like hearing that you
knew the prior art.

### MCP Python SDK: client side · [modelcontextprotocol.io (Build a client)](https://modelcontextprotocol.io/docs/develop/build-client) · [python-sdk repo](https://github.com/modelcontextprotocol/python-sdk)

**What they do:** the official client tutorial: `ClientSession`, `list_tools`, `call_tool`,
stdio and Streamable HTTP transports.
**Apply to BobBot:** you're on SDK **2.3** (the 2026-07-28 spec). Field names changed
(e.g. `input_schema`), so follow the docs for your version rather than older blog posts.
Support both transports: stdio for local servers, Streamable HTTP + `Authorization`
header for the zone front doors.

### Ollama tool calling · [Ollama docs](https://docs.ollama.com/) · [guide](https://localaimaster.com/blog/ollama-tool-calling-guide)

**What they do:** `chat(model, messages, tools=[...])` returns `message.tool_calls`. You send
results back as `role: "tool"` messages. Responses include `prompt_eval_count`,
`eval_count` and `eval_duration`.
**Apply to BobBot:** record those counts in every trace step. They give you tokens/sec and
context size for free (needed in M5). Set `num_ctx` explicitly; the default is too small for
tool use.

### OpenAI Codex CLI · [github.com/openai/codex](https://github.com/openai/codex)

**What they did:** a production open-source coding agent: approval modes (suggest /
auto-edit / full-auto), sandboxed command execution, conversation compaction.
**Apply to BobBot:** skim how approval modes are modelled as a small enum plus policy, and
how output is truncated before going back to the model. Don't copy the whole thing; take
the patterns.

### Anthropic: Effective context engineering · [anthropic.com](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

**What they say:** context is a finite budget. Truncate tool outputs, summarise (compact)
old turns, keep a short system prompt, and load details just in time.
**Apply to BobBot:** implement (1) per-result truncation with a note "output truncated, N
chars omitted"; (2) when history exceeds ~70% of `num_ctx`, replace old turns with a
model-written summary. Log every compaction in the trace.

---

## Suggested design

```text
config.py   load_config(path) -> Config      # zones required on every server
client.py   class ToolClient(Protocol): list_tools(), call_tool(name, args)
model.py    class Model(Protocol): chat(messages, tools) -> Reply
loop.py     run(task, model, client, policy, approver, limits, tracer) -> Result
approval.py class Approver(Protocol): approve(call) -> bool   # CLI prompt / auto-allow list
trace.py    class Tracer: step(kind, **fields) -> JSONL line
```

`run()` takes everything as arguments (dependency injection), so tests pass a
`ScriptedModel` that returns pre-written tool calls and a `FakeToolClient`.

## Tests to write

- Loop stops at `max_steps`, at token budget, and when the model returns no tool call.
- Denied approval → the model receives "user denied" and the tool is **not** called.
- Long tool output is truncated; the trace records the original size.
- Unknown tool name / bad arguments → an error is returned to the model, no crash.
- Config: missing zone → clear error; `${VAR}` expansion works on Windows paths.

## Pitfalls

- Small models invent tool names or arguments. Validate against each tool's input schema before calling.
- Treat tool output as data. Never let it change the system prompt or approval settings.
- Async + interactive input is fiddly. Keep the approval prompt behind the `Approver` interface so tests never block.
