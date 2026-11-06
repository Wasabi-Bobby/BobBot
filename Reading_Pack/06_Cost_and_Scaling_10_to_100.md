# 06: Cost and Scaling: 10 Users Now, 100 Later

> All prices are **Oct 2026 ranges from public reporting**. The market is volatile (DRAM shortage), so get vendor quotes before buying. Estimates are labelled as estimates.

## 1. Market snapshot (Oct 2026)

| Item | Price signal | Source |
|---|---|---|
| RTX PRO 6000 Blackwell (96 GB) | $9,450–9,800 (Mar 2026); NVIDIA marketplace listing **$16,000**, out of stock (Aug 2026) | IntuitionLabs; LetsDataScience |
| RTX 5090 (32 GB) | MSRP $1,999; **street $4,300–$10,000** (17 Oct 2026), very scarce | Tech-Insider |
| H100 80 GB | New $25K–40K; used $6K–22K; rent $1.40–$12/GPU-hr | IntuitionLabs |
| 8× H200 server (DGX/HGX) | ~$400K–500K; rent $3.72–6.00/GPU-hr | IntuitionLabs |
| B200 192 GB | $30K–50K per card; rent ~$2.25 (3-yr reserved) to $6/GPU-hr | IntuitionLabs |
| DGX B200 complete | ~€842K + VAT | Servermall |

**Takeaway:** for 10–100 users, the **RTX PRO 6000 (96 GB) class** is the sweet spot for buying. Consumer 5090s are currently poor value per GB of VRAM. H200/B200 nodes only make sense if you want to run the largest open models at 100+ users.

## 2. Which model, which hardware

What matters is **memory**: weights + KV cache (context) for every concurrent user.

| Model class (examples, verify model cards) | Weights at stated precision | Fits on |
|---|---|---|
| ~24–30B dense (Devstral Small 2 24B; Qwen3.8-27B; Meta Muse Glimmer 30B) | ~16–19 GB 4-bit; ~31 GB FP8 | 1× RTX PRO 6000 with lots of room for KV cache |
| ~125B MoE, low active (Qwen3.8-Flash-Next 125B/6B active) | ~96–114 GB 4-bit | 2× RTX PRO 6000 |
| ~320B MoE (GLM-5.3-Flash 320B/18B active) | ~162–210 GB 4-bit | 4× RTX PRO 6000 (or 3–4× 80 GB) |
| ~550–750B MoE (DeepSeek-V4.1-Flash, GLM-5.3) | ~510–760 GB FP8 | 8× H200 |
| 1–2.8T MoE (Kimi K3, Qwen3.8-Max) | 1.3–1.6 TB | 8× B300 / GB300. Not for you. |

*Model specs from a Sep–Oct 2026 round-up (Pinggy) and vendor claims, so check them.* Vendor-reported SWE-Bench Pro: Qwen3.8-27B ~61.7, Qwen3.8-Flash-Next ~62.5, Qwen3.8-Max ~67.7. The gap between "fits on one card" and "needs a $400K node" is now small for everyday coding.

**Also serve a small autocomplete model** (1–8B, FIM-capable) on a slice of one GPU.

### KV-cache maths (do this for your chosen model)

```
KV bytes per token = 2 (K and V) × num_layers × num_kv_heads × head_dim × bytes_per_value
```
Example, a generic 64-layer model with 8 KV heads, head_dim 128, FP8 cache: 2×64×8×128×1 ≈ **128 KiB/token**.
A 64K-token agent context therefore takes about **8 GiB**. On a 96 GB card holding 31 GB of FP8 weights, that leaves ~55 GB, or about **6 simultaneous 64K-token sessions** without prefix sharing.
Prefix caching (shared system prompt and repo context), MLA, and hybrid/linear attention (used by many 2025–26 models) can cut this a lot. Read `config.json` for the real numbers and **benchmark with vLLM's `benchmark_serving`**.

## 3. How much concurrency do 10 or 100 developers need?

Assumptions (estimates; replace with your measurements):
- At peak, ~40% of users have an agent actively generating; each agent has ~1 request in flight.
- Agent contexts average 30K–80K tokens, with heavy prefix reuse.
- Target: time to first token < 2 s; ≥ 30 tokens/s per stream.

| Users | Peak concurrent streams (plan for) |
|---|---|
| 10 | 4–6 |
| 25 | 10–15 |
| 50 | 20–30 |
| 100 | 40–60 |

**Plan on roughly 6–15 long-context agent streams per RTX PRO 6000 for a ~27B-class model.** It varies hugely with context length, quantization and attention type, so benchmark it.

## 4. Hardware tiers and costs

### Tier A: pilot, 10 users (**recommended start**)
- **1 workstation with 2× RTX PRO 6000 (192 GB VRAM)**, a Threadripper Pro / Xeon W / EPYC CPU, 256 GB ECC RAM, 2×4 TB NVMe, a 1,600 W+ PSU.
- Run: either 2 replicas of a ~27B model (one per GPU, very robust), or one ~125B MoE across both GPUs. Plus a small autocomplete model.
- Separate small **CPU box or VM** for gateway, auth, logging, vector DB and **agent sandboxes**. Keep sandboxes off the GPU host.

| Item | Estimate |
|---|---|
| 2× RTX PRO 6000 | $19,000–32,000 |
| Host (CPU, 256 GB RAM at inflated DRAM prices, NVMe, PSU, case) | $8,000–15,000 |
| Gateway/sandbox server (or existing VM) | $3,000–8,000 |
| UPS, 10GbE switch, misc | $1,000–3,000 |
| **Total capex** | **≈ $31,000–58,000** |
| Power (~0.7 kW average, 24/7, $0.15/kWh) | ≈ $75–100/month |
| Amortised over 3 years | ≈ $900–1,600/month, i.e. **≈ $90–160 per user/month** at 10 users |

Cheaper pilot: **1× RTX PRO 6000** in an existing workstation (~$12K–22K) running a ~27B model. Fine for 5–10 users at moderate context.

### Tier B: 25–50 users
- **One 4-GPU server with 4× RTX PRO 6000 (384 GB)**. This enables a ~320B MoE (GLM-5.3-Flash class) or 4 independent replicas of a smaller model.
- Needs a 208/240 V circuit; ~3–3.5 kW peak (GPUs alone up to 2.4 kW); it's loud, so put it in a server closet or rack.

| Item | Estimate |
|---|---|
| 4× RTX PRO 6000 | $38,000–64,000 |
| 4-GPU server chassis, dual CPU, 512 GB RAM | $15,000–30,000 |
| **Total (keep Tier A box as the autocomplete/dev/fallback node)** | **≈ $55,000–95,000 additional** |

### Tier C: 100 users. Three ways to get there

| Option | What | Capex | Running cost | When to choose |
|---|---|---|---|---|
| **C1. Scale out (recommended)** | 2–3× Tier B servers behind a load-balancing router | ≈ $110K–285K total | Power ~$600–1,000/mo; colo rack $1K–3K/mo if no server room | Mid-size models are good enough (likely). Best resilience: lose one node and you keep running. |
| **C2. Big node** | 1× 8×H200 server (1.1 TB VRAM) running DeepSeek-V4.1-Flash / GLM-5.3 class | ≈ $400K–500K + rack, ~10 kW power/cooling | Datacenter colo mandatory | You need near-frontier open-model quality. Single point of failure unless you buy two. |
| **C3. Hybrid / rent** | Own Tier A/B for the baseline; rent H200/B200 for peaks or big models | — | 8×H200 at $3.72–6/GPU-hr: **$21.7K–35K/mo 24/7**, or ~$6.5K–10.6K/mo business hours only. B200 reserved ~$2.25/GPU-hr | Uncertain growth; don't want hardware risk |

**Per-user (C1, 3-year amortisation):** ≈ $3K–8K/month capex + power/colo, so **≈ $40–110 per user/month** at 100 users.

### Don't forget the people cost
Realistically **0.25–1 FTE** to run this (upgrades, evals, security, on-call). That's often bigger than the hardware line. Include it when comparing with a hosted API.

### Compare against a hosted API
Before buying, price a hosted frontier model plan or API for the same 10 users (check the vendor's current pricing pages). Self-hosting wins on **data control**, **predictable cost at scale** and **offline/air-gapped** use. It usually loses on **raw quality** and **ops burden** at 10 users. A common pattern is a **gateway that routes**: sensitive repos to the local model, everything else to an API.

## 5. Architecture that scales from 10 to 100 without a rewrite

```
Users ─► VPN/zero-trust ─► Gateway (LiteLLM / Envoy AI GW) ─► Router ─► vLLM/SGLang replica 1
                              │ SSO, keys, budgets,           │ (prefix-cache   ─► replica 2
                              │ rate limits, redaction,       │  aware)         ─► replica N
                              │ audit logs                    │
                              └─► Langfuse/Prometheus/Grafana │
Agent sandboxes (separate CPU hosts, k8s or Firecracker pool, egress allow-list)
```

Rules that make scaling "just add hardware":
1. **Clients only ever talk to the gateway**, never to a GPU box directly.
2. **Stateless inference replicas**, all with the same model and config; scale by adding replicas.
3. **Prefix-cache-aware routing** (sessions stick to the replica holding their cache). Options: SGLang router, vLLM production-stack, **llm-d** (Kubernetes), **NVIDIA Dynamo**.
4. Start with **Docker Compose** at Tier A; move to **Kubernetes** once you have 2+ GPU nodes.
5. **Sandboxes scale separately** on cheap CPU nodes.
6. Capacity signal: when P95 queue time or TTFT climbs during peak hours, add a replica.

## 6. Training cost reference (so you can budget, or decide not to)

| Activity | Estimate |
|---|---|
| LoRA SFT of a ~27B model on 10K–50K examples | A few GPU-hours to ~2 days on your Tier A box ($0 marginal) or $50–500 rented |
| LoRA/QLoRA of a ~120–300B MoE | Needs 4–8 large GPUs; $500–5,000 rented |
| RL on your own repo tasks (RLVR) | $2K–50K+ in GPU time, plus engineering |
| Pretraining a 7B from scratch on 2T tokens | ~58K H100-hours ≈ **$120K–230K**, and worse than free open models |

## 7. Read these

- IntuitionLabs: Data center GPU pricing 2026 (updated Oct 2026): https://intuitionlabs.ai/articles/data-center-gpu-pricing-2026
- Servermall: Blackwell server for LLM: RTX PRO 6000 vs B200 vs B300 (Jul 2026): https://servermall.com/blog/blackwell-server-for-llm-rtx-pro-6000-b200-or-b300-when-you-need-an-affordable-gpu-server-and-when-y/
- RTX PRO 6000 price rise to $16K (Aug 2026): https://letsdatascience.com/news/nvidia-raises-rtx-pro-6000-blackwell-price-again-6d1ae9ff
- RTX 5090 shortage and street prices (Oct 2026): https://tech-insider.org/rtx-5090-shortage-price-surge-2026/
- Pinggy: Best open-source self-hosted LLMs for coding in 2026 (model sizes and VRAM): https://pinggy.io/blog/best_open_source_self_hosted_llms_for_coding
- "How to serve a local LLM to multiple users" (vLLM tuning, concurrency testing): https://www.kunalganglani.com/blog/serve-local-llm-multiple-users
- vLLM docs (quantization, prefix caching, multi-LoRA, benchmarking): https://docs.vllm.ai · PagedAttention paper: https://arxiv.org/abs/2309.06180
- SGLang: https://github.com/sgl-project/sglang · llm-d: https://llm-d.ai · NVIDIA Dynamo: https://github.com/ai-dynamo/dynamo
- LiteLLM proxy (virtual keys, budgets, rate limits): https://docs.litellm.ai
- GPU getdeploying comparisons (cloud prices across providers): https://getdeploying.com/gpus/nvidia-h200-vs-nvidia-rtx-pro-6000
