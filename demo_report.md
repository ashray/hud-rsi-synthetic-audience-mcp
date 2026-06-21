# Synthetic Audience Demo Report

## Hypothesis

The fine-tuned Gemma verifier should produce better synthetic-audience feedback than a generic baseline model when the question is framed as:

> Given this asset and this target audience, predict whether it will resonate, what the audience will think, and what edits would improve fit.

This is a good hackathon hypothesis because the training data is aligned with audience/persona judgement:

| Training Signal | Product Translation | Demo Evidence |
| --- | --- | --- |
| AlignX preference prediction | Which message a profiled audience prefers | Compare feedback specificity on the same draft |
| BehaviorChain next-action prediction | What a persona is likely to do next | Predict objections, likely reactions, and next step |
| Binary verifier reward | Objective before/after metric | Fireworks reward curve before/after RFT |

## Current RFT Evidence

- Job: `accounts/ashraymalhotra1-m6wa/reinforcementFineTuningJobs/odysim-verifier-gemma4-rft-20260621`
- State at latest check: failed in the Fireworks trainer container after evaluator success
- First observed reward score: `0.38125` over `160` rollout candidates
- Resumed reward score: `0.36875` over `160` rollout candidates
- Retry job: `accounts/ashraymalhotra1-m6wa/reinforcementFineTuningJobs/odysim-verifier-gemma4-rft-retry-20260621-1155`
- Retry score: `0.475` over `40` rollout candidates
- Eval errors: `0` across observed Fireworks evaluator runs
- RL output model target was not produced; model lookup returned `NotFound`
- Emergency SFT fallback completed:
  - SFT job: `accounts/ashraymalhotra1-m6wa/supervisedFineTuningJobs/odysim-verifier-gemma4-sft-20260621-1228`
  - SFT output model: `accounts/ashraymalhotra1-m6wa/models/odysim-verifier-gemma4-sft-20260621-1228`
  - Model state: `READY`
  - Model kind: `HF_PEFT_ADDON`
  - Base model: `accounts/fireworks/models/gemma-4-26b-a4b-it`
  - Training loss moved from `5.9634` at step 1 to `0.8583` at step 40

## Demo Flow

1. Paste a blog post draft into the MCP tool.
2. Define the target audience in one paragraph.
3. Run hosted feedback with `backend="auto"`.
4. Show the intended tuned path and the Fireworks evidence gathered so far.
5. Show the comparison table: specificity, preference prediction, objections, and concrete edits.
6. Be explicit that the RL-tuned model was not produced because Fireworks' RFT trainer container failed, but a fallback SFT Gemma 4 LoRA addon completed and is `READY`.

## Comparison Rubric

| Dimension | Baseline GPT/Claude | Tuned Synthetic Audience Model |
| --- | --- | --- |
| Audience specificity | Often useful but generic | Should reference target persona constraints more directly |
| Preference judgement | May hedge | Should make a clearer resonance prediction |
| Objection prediction | Broad objections | Should identify likely audience-specific friction |
| Iteration loop | General copy advice | Should recommend edits tied to the predicted reaction |
| Metric | No task-native reward | Fireworks verifier reward snapshots plus completed SFT training loss movement |

## Honest Claim

We are not claiming the RFT model is a better general writer than GPT or Claude.

We are claiming we built the narrow synthetic-audience judgement environment, dataset, evaluator, MCP product loop, and Fireworks RFT wiring. Fireworks successfully evaluated Gemma 4 rollouts, but the RFT trainer container failed before producing an RL-tuned model. As a fallback, we completed a small supervised Gemma 4 LoRA fine-tune on the same verifier examples.

## Report-Ready Demo Copy

Synthetic Audience MCP turns audience-verifier training into a product workflow. A creator can paste a draft blog post, pitch, email, or landing page, define the target audience, and receive a structured resonance readout: predicted score, likely reactions, likely objections, suggested edits, and the next reader test.

The hosted version uses GPT, Claude, or Fireworks depending on configured provider keys. The Fireworks RFT path is implemented and produced reward snapshots, but did not complete because the Fireworks trainer container failed. A fallback SFT path completed and produced a READY Gemma 4 LoRA addon. The intended evidence is not prettier prose; it is more audience-specific judgement tied to verifier-style training signals.
