"""
docs-fetch: an MCP server for the EXTERNAL zone.

It fetches public documentation pages, but ONLY from allow-listed domains and
ONLY through the egress proxy (squid). It has no access to code, secrets or
internal systems, so even if a fetched page contains a prompt injection there
is nothing private in this zone for it to steal.
"""
import hmac
import json
import logging
import os
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import httpx
import uvicorn
from mcp.server.fastmcp import FastMCP

TOKEN = Path(os.environ.get("MCP_TOKEN_FILE", "/run/secrets/mcp_token")).read_text().strip()
# Second, independent allow-list (squid enforces the same list at the network layer).
ALLOWED = {d.strip().lower() for d in os.environ.get(
    "ALLOWED_DOMAINS", "docs.python.org,developer.mozilla.org").split(",") if d.strip()}
MAX_CHARS = 20_000

logging.basicConfig(level=logging.INFO, format="%(message)s")
audit_log = logging.getLogger("audit")


def audit(tool: str, **fields) -> None:
    audit_log.info(json.dumps({"ts": round(time.time(), 3), "tool": tool, **fields}))


def allowed(host: str) -> bool:
    host = host.lower()
    return any(host == d or host.endswith("." + d) for d in ALLOWED)


mcp = FastMCP("external-docs-fetch", host="0.0.0.0", port=8000, stateless_http=True)


@mcp.tool()
def fetch_doc(url: str) -> str:
    """Fetch a public documentation page (allow-listed sites only) and return its text."""
    u = urlparse(url)
    audit("fetch_doc", url=url)
    if u.scheme != "https" or not u.hostname or not allowed(u.hostname):
        raise ValueError(f"Domain not allowed. Allowed: {sorted(ALLOWED)}")
    # httpx picks up HTTPS_PROXY from the environment -> all traffic goes via squid.
    # follow_redirects=False so a redirect can't bounce us to a non-allowed site.
    r = httpx.get(url, timeout=15, follow_redirects=False)
    r.raise_for_status()
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", r.text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text[:MAX_CHARS]


class BearerAuth:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            supplied = dict(scope.get("headers") or []).get(b"authorization", b"").decode()
            if not hmac.compare_digest(supplied, f"Bearer {TOKEN}"):
                audit("auth_denied", client=str(scope.get("client")))
                await send({"type": "http.response.start", "status": 401,
                            "headers": [(b"content-type", b"text/plain")]})
                await send({"type": "http.response.body", "body": b"unauthorized"})
                return
        await self.app(scope, receive, send)


if __name__ == "__main__":
    uvicorn.run(BearerAuth(mcp.streamable_http_app()), host="0.0.0.0", port=8000)
