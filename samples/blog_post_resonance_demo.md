# Blog-Post Resonance Demo

## Asset Type

blog_post

## Goal

Improve resonance before publishing.

## Audience Profile

Technical startup founders who write launch posts and want fast, credible feedback from people like their target readers.

## Draft Asset

We are building a tiny MCP tool for founders who publish online. Paste a draft post, define who should care, and get a resonance score, likely objections, and edits before shipping.

Instead of generic copy advice, it predicts how technical founders will react to claims, proof, and call to action. The first version works with GPT or Claude, and the tuned Fireworks model will plug in once the RFT job finishes.

## MCP Calls

Baseline:

```text
synthetic_audience_feedback(
  asset_text=<Draft Asset>,
  audience_profile=<Audience Profile>,
  asset_type="blog_post",
  goal="Improve resonance before publishing",
  backend="baseline"
)
```

Tuned, once Fireworks is ready:

```text
synthetic_audience_feedback(
  asset_text=<Draft Asset>,
  audience_profile=<Audience Profile>,
  asset_type="blog_post",
  goal="Improve resonance before publishing",
  backend="tuned"
)
```
