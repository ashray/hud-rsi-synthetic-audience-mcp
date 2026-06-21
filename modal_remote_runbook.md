# Modal Remote MCP Runbook

## Deployed Endpoint

Keyed endpoint for the live demo:

```text
https://ashraymalhotra1--synthetic-audience-mcp-keyed-mcp-app.modal.run/mcp
```

Safe no-key endpoint for connectivity checks:

```text
https://ashraymalhotra1--synthetic-audience-mcp-mcp-app.modal.run/mcp
```

Both endpoints serve the same `synthetic_audience_feedback` tool over Streamable HTTP.

## Deploy

Safe connectivity-only deployment:

```bash
cd synthetic-audience-mcp
../.venv/bin/python -m modal deploy modal_app.py
```

Keyed deployment after you explicitly create the Modal secret:

```bash
cd synthetic-audience-mcp
../.venv/bin/python -m modal deploy modal_app_keyed.py
```

## Test

```bash
cd synthetic-audience-mcp
../.venv/bin/python - <<'PY'
import asyncio
from fastmcp import Client

URL = "https://ashraymalhotra1--synthetic-audience-mcp-keyed-mcp-app.modal.run/mcp"

async def main():
    async with Client(URL) as client:
        tools = await client.list_tools()
        print([tool.name for tool in tools])

asyncio.run(main())
PY
```

Expected:

```text
['synthetic_audience_feedback']
```

## Provider Key

The safe deployment intentionally has no API key attached. It proves that remote MCP connectivity works, but real model feedback requires one of:

- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `FIREWORKS_API_KEY`

Adding a provider key to Modal means that anyone with the public MCP URL may be able to spend that key through this tool. For a judged demo, either add the key right before judging and remove it afterwards, or add authentication before exposing a keyed endpoint.

The keyed deployment currently uses the `synthetic-audience-mcp` Modal secret with `OPENAI_API_KEY`.

After judging, delete the Modal secret or rotate the provider key.
