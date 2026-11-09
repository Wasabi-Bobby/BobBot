# servers/

BobBot's MCP servers, one folder per server, grouped by zone (ROADMAP M1).

```text
servers/
├── private/
│   └── code-search/      # migrate from internal-mcp/code-search
└── external/
    ├── docs-fetch/       # migrate from internal-mcp/docs-fetch
    └── weather/          # migrate from MyFirstMCP/weather (demo)
```

Rules for every server: read-only unless there's an ADR saying otherwise, token auth,
audit log line per call, non-root container, pinned dependencies, and a `--network none`
(private) or proxy-only (external) test proving it can't reach where it shouldn't.
