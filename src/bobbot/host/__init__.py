"""The host: BobBot's agent loop (ROADMAP M2, guide: docs/guides/M2_host_agent_loop.md).

You write this. Suggested modules:

    config.py   load mcp_servers.json (mcpServers format) with ${VAR} expansion
    client.py   connect to MCP servers (stdio + Streamable HTTP), list/call tools
    model.py    thin wrapper around the Ollama chat API (tools in, tool_calls out)
    loop.py     the agent loop: model -> approve -> call tool -> feed result -> repeat
    approval.py human-in-the-loop prompts and allow-lists
    trace.py    append every step to a JSONL trace (needed for evals in M4/M5)

Keep the model and MCP client behind small interfaces so tests can swap in fakes.
"""
