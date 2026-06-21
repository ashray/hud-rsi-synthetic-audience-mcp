# Hackathon Demo Script

## 30-Second Setup

"This is a synthetic-audience MCP server. You paste a draft asset and define the audience. It returns a structured prediction: resonance, likely reactions, objections, concrete edits, and a next reader test."

"The narrow claim matters: we are not saying the tuned model is a better general writer. We are testing whether verifier-style audience/persona training improves structured audience judgement."

## Live Flow

1. Open Codex or ChatGPT with the `synthetic-audience` MCP server configured.
2. Ask for feedback on `samples/blog_post_resonance_demo.md`.
3. Use `backend="baseline"` for GPT/Claude/Fireworks-generic/local fallback.
4. If the RFT output model is available, run the same prompt with `backend="tuned"`.
5. Call `compare_feedback_sources` with both outputs.

## Talk Track

"The product loop is intentionally simple. Instead of waiting for a panel or asking a general model for generic copy advice, the creator gets a target-audience judgement pass before publishing."

"The RFT data is aligned with this because it trains on preference judgement and persona-conditioned next-action prediction. That maps directly to the output fields: resonance, reactions, objections, edits."

"The demo still works without the tuned model. The local heuristic keeps the MCP nonblank, and the report marks tuned feedback as pending until Fireworks exposes the completed model."

## Win Condition

Show that the tuned output, when available, is more target-specific than the baseline:

- It references the audience's constraints.
- It makes a clearer resonance prediction.
- It predicts objections the audience would actually raise.
- It suggests edits tied to those reactions.
- It has a task-native reward curve from the verifier job.
