"""Modal deployment wrapper for the keyed Synthetic Audience MCP server."""

from __future__ import annotations

import modal

APP_NAME = "synthetic-audience-mcp-keyed"
MCP_PATH = "/mcp"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("fastmcp", "httpx")
    .add_local_file("server.py", "/root/server.py")
)

app = modal.App(APP_NAME, image=image)


@app.function(
    secrets=[modal.Secret.from_name("synthetic-audience-mcp")],
    min_containers=0,
)
@modal.concurrent(max_inputs=20)
@modal.asgi_app()
def mcp_app():
    import sys

    sys.path.insert(0, "/root")
    from server import mcp

    return mcp.http_app(
        path=MCP_PATH,
        transport="streamable-http",
        stateless_http=True,
    )
