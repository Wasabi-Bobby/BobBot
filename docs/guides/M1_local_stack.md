# M1 Guide: One-Command Local Stack

**What you're building:** `docker compose up` starts Ollama, both MCP zones, the egress
proxy and the front doors. An automated test suite proves the isolation holds.

Starting point: `internal-mcp/` (design and README), `MyFirstMCP/weather`.

---

## How others do it

### Docker Compose networking and internal networks · [Compose networks reference](https://docs.docker.com/reference/compose-file/networks/) · [Bridge network driver](https://docs.docker.com/engine/network/drivers/bridge/)

**What they do:** `internal: true` creates a network with no gateway to the outside. Containers
can only talk to other containers on it. Containers on internal networks also can't publish
ports, which is why the design uses an edge proxy attached to two networks.
**Apply to BobBot:** this is the core enforcement mechanism for the private zone. When you
move the compose file to `deploy/`, keep the zone networks `internal` and keep every MCP
server off the `user_edge` network. Read the bridge-driver page section on internal
networks so you can explain *why* it blocks egress (no default route) in an interview.

### Ollama in Docker · [ollama/ollama on Docker Hub](https://hub.docker.com/r/ollama/ollama) · [Ollama docs](https://docs.ollama.com/)

**What they do:** the official image serves the API on port 11434 and stores models in
`/root/.ollama`. GPU access on Windows/WSL needs the NVIDIA container toolkit (Docker
Desktop includes GPU support with recent NVIDIA drivers).
**Apply to BobBot:** add an `ollama` service on a `model` network that the host can reach.
Mount a named volume for models. **Pull models once** with internet access, then run with
the network locked down. Put Ollama on an internal network too and confirm it still serves
from its volume. `OLLAMA_CONTEXT_LENGTH` sets the default context (raise it for tool use).

### Open WebUI's compose setup · [github.com/open-webui/open-webui](https://github.com/open-webui/open-webui)

**What they do:** a widely used self-hosted chat UI. Their compose examples wire Ollama plus
the UI with volumes, healthchecks and environment-based config, and they publish
air-gapped/offline guidance.
**Apply to BobBot:** read their `docker-compose.yaml` for idioms: named volumes,
`restart: unless-stopped`, environment variables for endpoints. Optional: Open WebUI makes
a good **external-zone host** (a separate UI with no repo access, per ADR 0002).

### Compose healthchecks and startup order · [Control startup order](https://docs.docker.com/compose/how-tos/startup-order/)

**What they do:** `healthcheck:` plus `depends_on: {svc: {condition: service_healthy}}`
makes services wait until their dependencies actually work, not just started.
**Apply to BobBot:** your Python servers have no curl in the image, so use a Python
one-liner healthcheck that opens a TCP connection to port 8000. Have edges wait on servers,
and the host wait on Ollama.

### Docker MCP Gateway · [docs](https://docs.docker.com/ai/mcp-catalog-and-toolkit/mcp-gateway/) · [github.com/docker/mcp-gateway](https://github.com/docker/mcp-gateway)

**What they do:** run each MCP server in its own container, with profiles and per-tool
enable/disable, from Docker Desktop.
**Apply to BobBot:** useful for trying third-party servers quickly. For BobBot's own stack,
plain compose gives you full control over networks, which is the point of the project.
Mention in an ADR why you chose compose over the gateway for core isolation.

### MCP Inspector · [modelcontextprotocol.io docs: Inspector](https://modelcontextprotocol.io/docs/tools/inspector)

**What they do:** a browser UI to connect to any MCP server (stdio or HTTP, with headers)
and call tools by hand.
**Apply to BobBot:** use it to check each server after migration (`npx @modelcontextprotocol/inspector`).
Then automate the same checks in pytest.

### pytest + Docker integration testing · [pytest markers](https://docs.pytest.org/en/stable/how-to/mark.html) · [Testcontainers for Python](https://testcontainers-python.readthedocs.io/)

**What they do:** mark slow tests that need real infrastructure and run them separately.
Testcontainers starts containers from tests. Simpler projects shell out to
`docker compose exec`.
**Apply to BobBot:** turn the 9 checks in `internal-mcp/README.md` (Step 10) into
`tests/integration/test_isolation.py`, marked `@pytest.mark.integration`, using
`subprocess.run(["docker", "compose", "-f", "deploy/docker-compose.yml", "exec", ...])`.
"Should fail" checks assert a non-zero exit code. CI skips them (`-m "not integration"`);
you run them locally. Optionally add a CI job that runs compose on the GitHub runner.

### Trivy image scanning (pinned safely) · [Trivy docs](https://trivy.dev/) · [compromise write-up](https://snyk.io/articles/trivy-github-actions-supply-chain-compromise/)

**What they do:** scan container images for vulnerable OS and Python packages.
**Apply to BobBot:** add a CI job that builds `servers/*` images and scans them. After
March 2026, use either `aquasecurity/trivy-action` pinned **by SHA** to a release the
maintainers confirmed clean, or the Trivy binary at a verified version with checksum
verification. Write a devlog entry on how you verified it.

---

## Order of work

1. `git mv` the folders (keeps history), update paths in compose.
2. Remove the migrated paths from ruff `extend-exclude` and `.semgrepignore`; fix lint (`S104` → justified `noqa`).
3. Add Ollama, healthchecks, `make-secrets.py`.
4. `docker compose up -d --build` → check by hand with Inspector.
5. Write the integration tests.
6. CI image build + scan.
7. Rough demo GIF (ScreenToGif on Windows is free).

## Tests to write

- Each of the 9 isolation checks (internet, DNS, cross-zone, proxy bypass, allow-list deny/allow, no-token 401, path traversal).
- Unit tests for `safe_path()` and the search limits (these run in normal CI, no Docker).

## Pitfalls

- Docker Desktop on Windows: bind mounts from `C:\` are slow. Keep the code mirror inside WSL or use a named volume.
- Your drive is nearly full. Models are 5–20 GB, so clean up first.
- `internal: true` networks still resolve container names. Test that external names *don't* resolve.
