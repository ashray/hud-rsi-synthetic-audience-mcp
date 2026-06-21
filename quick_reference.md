# Synthetic Audience MCP Quick Reference

## What This MCP Does

This MCP exposes one tool:

```text
synthetic_audience_feedback
```

Use it to paste draft copy, describe the target audience, and get:

- predicted resonance score
- likely audience reactions
- likely objections
- suggested edits
- best next reader test

## Judge-Ready Remote MCP URL

```text
https://ashraymalhotra1--synthetic-audience-mcp-keyed-mcp-app.modal.run/mcp
```

This endpoint is hosted on Modal. Provider keys are attached through Modal secrets, not stored in this repository.

## Add It To Codex

Add this to Codex MCP config:

```toml
[mcp_servers.synthetic-audience-remote-keyed]
enabled = true
url = "https://ashraymalhotra1--synthetic-audience-mcp-keyed-mcp-app.modal.run/mcp"
```

After adding it, restart or refresh Codex so it discovers the tool.

## First Test Prompt

Ask Codex:

```text
Use the synthetic-audience MCP to evaluate this pitch:

Asset:
We are building a remote MCP tool that lets founders paste launch copy and get target-audience resonance feedback before publishing.

Audience:
Technical startup founders who write online, care about credible feedback, and want fast iteration before posting.

Asset type: pitch
Goal: Make the pitch feel more concrete and demo-ready.
```

Expected result: Codex should call `synthetic_audience_feedback` and return a structured response with a provider, model, resonance score, reactions, objections, edits, and next test.

## Sample Use Cases

### 1. Blog Post Feedback

```text
Evaluate this blog post draft for AI founders. Tell me whether it will resonate, what objections they will have, and what edits would make it stronger.
```

Good for testing whether a post is too generic before publishing.

### 2. Landing Page Copy

```text
Use the synthetic-audience MCP on this landing page copy. Audience: developer-tool founders evaluating whether to try an early product.
```

Good for finding unclear value props and missing proof.

### 3. Investor Pitch

```text
Evaluate this 1-paragraph pitch for seed-stage AI investors. Goal: make the problem and wedge feel sharper.
```

Good for checking whether the pitch has enough audience-specific stakes.

### 4. Product Launch Announcement

```text
Analyze this launch announcement for Hacker News readers. Predict likely reactions, likely objections, and concrete copy edits.
```

Good for anticipating skepticism before launch.

### 5. Email Campaign

```text
Evaluate this outbound email for technical founders. Goal: improve reply rate without sounding salesy.
```

Good for making cold/warm outreach more audience-aware.

## Direct Python Test

From this folder:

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
        result = await client.call_tool("synthetic_audience_feedback", {
            "asset_text": "We help founders test launch copy before publishing.",
            "audience_profile": "Technical startup founders who want fast, credible feedback.",
            "asset_type": "pitch",
            "goal": "Improve clarity and resonance.",
        })
        print(result.data)

asyncio.run(main())
PY
```

Expected first line:

```text
['synthetic_audience_feedback']
```

## Tool Parameters

```text
asset_text: the draft copy to evaluate
audience_profile: who should care about the copy
asset_type: blog_post, landing_page, pitch, email, announcement, etc.
goal: what the copy is supposed to achieve
backend: auto, openai, anthropic, fireworks, or tuned
```

Default `backend` is `auto`.

## Honest Demo Claim

Do say:

```text
This MCP turns audience/persona judgement into a practical feedback workflow for draft copy.
```

Do not overclaim:

```text
This model is a better general writer than GPT or Claude.
```

The narrow claim is that structured audience feedback can be exposed as a useful MCP product loop.

## Troubleshooting

If Codex cannot see the tool:

- confirm the remote URL ends in `/mcp`
- confirm the MCP config uses `url = ".../mcp"`
- restart or refresh Codex after editing MCP config

If the tool says no provider is configured:

- you are probably using the safe no-key endpoint
- switch to the keyed endpoint above

If the tool returns an OpenAI error:

- check whether the Modal secret contains `OPENAI_API_KEY`
- check whether the OpenAI key has quota
- redeploy `modal_app_keyed.py` after changing secrets

## Security Note

The keyed MCP URL is public. Anyone with the URL may be able to spend the attached API key through this tool.

After judging, delete the Modal secret or rotate the OpenAI key.
