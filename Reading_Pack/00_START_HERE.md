# Coding Assistant Reading Pack: Start Here

*Compiled 27 Oct 2026. Focus: cost, security, reliability.*

You've been away for about three years (roughly since the GPT-4 / Llama 2 era). This pack covers what changed and how a self-hosted coding assistant gets built today. Each file is a set of notes followed by the primary documents worth reading.

## Files in this pack

| # | File | What it covers | Time |
|---|------|----------------|------|
| 00 | START_HERE (this file) | What changed, the big picture, reading order | 10 min |
| 01 | How_Assistants_Are_Built_Today | The architecture: model, harness or agent loop, tools, MCP, context engineering | 1–2 h |
| 02 | How_Models_Are_Trained | Pretraining, mid-training, SFT, preference tuning, RL with verifiable rewards, reasoning models | 2–4 h |
| 03 | Updating_and_Maintaining | Evals, model upgrades, fine-tune vs. retrieval, LoRA, monitoring, drift | 1 h |
| 04 | Training_Data_Sources | Where corpus data comes from: web, code, post-training sets, licensing | 1 h |
| 05 | Security_and_Bad_Actors | OWASP LLM Top 10 (2026), agentic risks, prompt injection, sandboxing, supply chain | 2 h |
| 06 | Cost_and_Scaling_10_to_100 | Hardware tiers, cost estimates, concurrency maths, path from 10 to 100 users | 1 h |
| 07 | Reading_List | Every link, ranked by priority | reference |
| 08 | Glossary | Terms that didn't exist, or meant something else, in 2023 | reference |

**Suggested order:** 00, 01, 06 (to decide whether this is affordable), 05, then 02, 04 and 03.

---

## The ten biggest changes since ~2023

1. **Nobody small trains a model from scratch.** You pick an open-weight model (Qwen, DeepSeek, GLM, Kimi, Mistral/Devstral, NVIDIA Nemotron, Meta) and spend your effort on the *harness*: the software around the model. Fine-tuning, when it happens at all, is a small LoRA on top. Pretraining even a 7B model costs six figures (see file 06).
2. **The product is the agent loop, not the chat box.** Modern coding assistants (Claude Code, OpenAI Codex CLI, Cursor, Cline, OpenHands, Aider) run a loop: model → tool call (read file, grep, edit, run tests, shell) → result → model, until the task is done. Much of an assistant's quality comes from the tools and the context it is given, not only from the model.
3. **"Reasoning" models.** Since late 2024 (OpenAI o1, then DeepSeek-R1 in Jan 2025), models are trained with reinforcement learning to "think" at length before answering. Most current open models have a thinking mode. It costs more tokens but helps a lot on hard coding tasks.
4. **RL with verifiable rewards (RLVR) is the new post-training workhorse.** Instead of only RLHF with human preferences, labs reward the model when code passes tests or math checks out (GRPO and its variants). This is why coding ability jumped.
5. **Mixture-of-Experts (MoE) is everywhere.** Big open models have hundreds of billions to trillions of total parameters but activate only 3B–100B per token. They're fast for their size, but you still need memory for all of the weights. This drives the hardware decision.
6. **Long context is normal.** 128K–1M tokens. The hard part is no longer fitting text in, it's *context engineering*: choosing what to put in so the model isn't distracted, and paying for the KV-cache memory that long contexts use.
7. **MCP (Model Context Protocol)** is the de facto standard for plugging tools and data into assistants (Anthropic, Nov 2024; now industry-wide). Skills, sub-agents and agent-to-agent protocols (A2A) build on the same idea.
8. **Serving is a solved-ish commodity.** vLLM and SGLang (open source) give you an OpenAI-compatible API with continuous batching, paged KV cache, prefix caching, speculative decoding and quantization (FP8, FP4/NVFP4, AWQ, GGUF). TGI is now in maintenance mode.
9. **Security moved from "jailbreaks" to "agents doing damage."** The main risk is *prompt injection*: untrusted text (a README, an issue, a web page) hijacking an agent that has shell access and secrets. OWASP published a 2026 LLM Top 10 (Aug 2026), an Agentic Top 10 (Dec 2025) and a draft Agent Control Standard (Sep 2026).
10. **Hardware is expensive and scarce right now.** DRAM shortages pushed RTX 5090 street prices to roughly $4.3K–$10K (MSRP $1,999) in Oct 2026, and NVIDIA's own listing for the RTX PRO 6000 (96 GB) reached $16K in Aug 2026. Budget conservatively and get quotes.

## What "building a coding assistant" means in 2026

```
 [IDE / CLI / Web client]
          │  (SSO, per-user API key)
          ▼
 [AI gateway] ── auth · rate limits · budgets · logging · redaction · routing
          │
          ├──► [Inference servers: vLLM / SGLang]  ← open-weight model(s)
          │
          ├──► [Tool layer: MCP servers] ← repo search, git, tickets, docs, CI
          │
          └──► [Sandboxed execution] ← containers / gVisor / Firecracker VMs,
                                        no secrets, egress allow-list
 [Observability + evals] ← traces, cost per user, regression suite
```

You're building, in rough order of effort: (1) the harness and tools, (2) the gateway and security controls, (3) the eval suite, (4) the inference cluster, and only possibly (5) a fine-tune.

## Caveats

- Model names and benchmark scores released after mid-2026 (Qwen3.8, GLM-5.3, DeepSeek-V4.1, Kimi K3 and so on) come from secondary round-ups and vendor claims. Check each one's Hugging Face model card and licence before relying on it.
- Hardware prices are moving fast. Treat every number in file 06 as a range to validate with vendor quotes.
- Nothing here is legal advice. Dataset licensing and the EU AI Act both need a lawyer if you go beyond using an existing model internally.
