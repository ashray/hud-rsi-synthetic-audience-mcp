# Fireworks Deployment Runbook

Use this when the RFT job reaches `JOB_STATE_COMPLETED`.

## 1. Check Job

```bash
~/.local/bin/firectl rftj get \
  accounts/ashraymalhotra1-m6wa/reinforcementFineTuningJobs/odysim-verifier-gemma4-rft-20260621 \
  --output json
```

Expected:

- `state`: `JOB_STATE_COMPLETED`
- output model: `accounts/ashraymalhotra1-m6wa/models/odysim-verifier-gemma4-rft-20260621`
- reward curve in `output_metrics.curves.average.Score`

## 2. Deploy Or Load LoRA

The output model is a LoRA/addon-style model from RFT. Fireworks exposes two likely paths:

```bash
~/.local/bin/firectl deployment create \
  accounts/fireworks/models/gemma-4-26b-a4b-it \
  --deployment-id odysim-verifier-gemma4-base \
  --display-name odysim-verifier-gemma4-base \
  --enable-addons \
  --wait
```

Then load the tuned LoRA:

```bash
~/.local/bin/firectl model load-lora \
  accounts/ashraymalhotra1-m6wa/models/odysim-verifier-gemma4-rft-20260621 \
  --deployment accounts/ashraymalhotra1-m6wa/deployments/odysim-verifier-gemma4-base \
  --wait
```

If Fireworks instead materializes the RFT output as a directly deployable model, use:

```bash
~/.local/bin/firectl deployment create \
  accounts/ashraymalhotra1-m6wa/models/odysim-verifier-gemma4-rft-20260621 \
  --deployment-id odysim-verifier-gemma4-rft \
  --display-name odysim-verifier-gemma4-rft \
  --wait
```

## 3. Point MCP At The Tuned Model

```bash
export SYNTH_AUDIENCE_PROVIDER=fireworks
export SYNTH_AUDIENCE_MODEL=accounts/ashraymalhotra1-m6wa/models/odysim-verifier-gemma4-rft-20260621
```

Then run:

```bash
../.venv/bin/python synthetic-audience-mcp/server.py
```

For MCP clients, use the same environment values in `codex_mcp_config.example.json`.

You can also call the tool with `backend="tuned"` to select the Fireworks RFT model without changing the default provider.

For that call-specific path, set:

```bash
export SYNTH_AUDIENCE_TUNED_MODEL=accounts/ashraymalhotra1-m6wa/models/odysim-verifier-gemma4-rft-20260621
```

## 4. Demo Comparison

Use the same asset and audience twice:

1. Baseline: `backend="baseline"` or `SYNTH_AUDIENCE_PROVIDER=openai` / `anthropic`.
2. Tuned: `backend="tuned"` or `SYNTH_AUDIENCE_PROVIDER=fireworks` with the model set to the RFT output.

The report should compare:

- specificity to the target audience
- clarity of predicted objections
- usefulness of edits
- verifier reward curve before/after
