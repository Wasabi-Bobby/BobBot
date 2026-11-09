# deploy/

Everything needed to run the full stack with one command (ROADMAP M1):

```text
deploy/
├── docker-compose.yml    # migrate from internal-mcp/, add Ollama + healthchecks
├── edge/                 # front-door configs per zone
├── egress-proxy/         # squid allow-list
└── secrets/              # generated tokens, gitignored, never committed
```

Goal: `docker compose -f deploy/docker-compose.yml up -d` brings up the model, both zones
and both front doors, and `uv run pytest -m integration` proves the isolation holds.
