"""
code-search: an internal, read-only MCP server for the PRIVATE zone.

- Serves MCP over Streamable HTTP on port 8000 (inside its Docker network only).
- Exposes three read-only tools over a sanitized code mirror mounted at /data/repo.
- Requires a bearer token on every request (defence in depth: the network
  already limits who can reach it).
- Writes one JSON audit line per tool call to stdout (collected by `docker logs`).

It makes NO outbound connections and needs none: it only reads local files.
"""
import hmac
import json
import logging
import os
import re
import time
from pathlib import Path

import uvicorn
from mcp.server.fastmcp import FastMCP

# ---------- configuration ----------
ROOT = Path(os.environ.get("CODE_ROOT", "/data/repo")).resolve()
TOKEN = Path(os.environ.get("MCP_TOKEN_FILE", "/run/secrets/mcp_token")).read_text().strip()
MAX_FILE_BYTES = 200_000      # largest file we will return
MAX_LIST = 500                # most paths list_files returns
MAX_HITS = 50                 # most matches search_code returns
MAX_QUERY_LEN = 200           # stops huge or pathological search patterns
SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__"}

logging.basicConfig(level=logging.INFO, format="%(message)s")
audit_log = logging.getLogger("audit")


def audit(tool: str, **fields) -> None:
    audit_log.info(json.dumps({"ts": round(time.time(), 3), "tool": tool, **fields}))


def safe_path(rel: str) -> Path:
    """Resolve a user/model-supplied path and refuse anything outside ROOT
    (blocks ../ traversal and symlinks pointing elsewhere)."""
    p = (ROOT / rel).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError("Path is outside the allowed folder.")
    return p


def iter_files(base: Path):
    for p in base.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file() and not p.is_symlink():
            yield p


# host="0.0.0.0" so other containers on the internal network can reach it.
# stateless_http=True: no server-side session state to manage or leak.
mcp = FastMCP("internal-code-search", host="0.0.0.0", port=8000, stateless_http=True)


@mcp.tool()
def list_files(subdir: str = ".", pattern: str = "*") -> list[str]:
    """List files in the repository (read-only). `subdir` is relative to the repo
    root; `pattern` is a filename glob such as '*.py'."""
    base = safe_path(subdir)
    audit("list_files", subdir=subdir, pattern=pattern)
    out = []
    for p in iter_files(base):
        if p.match(pattern):
            out.append(str(p.relative_to(ROOT)))
            if len(out) >= MAX_LIST:
                break
    return out


@mcp.tool()
def read_file(path: str, start_line: int = 1, end_line: int = 400) -> str:
    """Read lines from a repository file (read-only). Lines are 1-based and inclusive."""
    p = safe_path(path)
    audit("read_file", path=path, start_line=start_line, end_line=end_line)
    if not p.is_file():
        raise ValueError("Not a file.")
    if p.stat().st_size > MAX_FILE_BYTES * 10:
        raise ValueError("File too large to read.")
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    chunk = "\n".join(lines[max(start_line - 1, 0):end_line])
    return chunk[:MAX_FILE_BYTES]


@mcp.tool()
def search_code(query: str, file_glob: str = "*", literal: bool = True) -> list[dict]:
    """Search repository files for text. With literal=True the query is plain text;
    with literal=False it is a regular expression. Returns path, line number and line."""
    if len(query) > MAX_QUERY_LEN:
        raise ValueError("Query too long.")
    pattern = re.compile(re.escape(query) if literal else query)
    audit("search_code", query=query, file_glob=file_glob, literal=literal)
    hits = []
    for p in iter_files(ROOT):
        if not p.match(file_glob) or p.stat().st_size > MAX_FILE_BYTES:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="strict")
        except (UnicodeDecodeError, OSError):
            continue  # skip binaries
        for n, line in enumerate(text.splitlines(), 1):
            if pattern.search(line):
                hits.append({"path": str(p.relative_to(ROOT)), "line": n, "text": line[:300]})
                if len(hits) >= MAX_HITS:
                    return hits
    return hits


class BearerAuth:
    """Tiny ASGI middleware: reject any HTTP request without the right token."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope.get("headers") or [])
            supplied = headers.get(b"authorization", b"").decode()
            if not hmac.compare_digest(supplied, f"Bearer {TOKEN}"):
                audit("auth_denied", client=str(scope.get("client")))
                await send({"type": "http.response.start", "status": 401,
                            "headers": [(b"content-type", b"text/plain")]})
                await send({"type": "http.response.body", "body": b"unauthorized"})
                return
        await self.app(scope, receive, send)


if __name__ == "__main__":
    uvicorn.run(BearerAuth(mcp.streamable_http_app()), host="0.0.0.0", port=8000)
