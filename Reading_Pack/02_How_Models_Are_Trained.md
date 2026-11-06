# 02: How Modern Models Are Trained

## 1. The pipeline (2026 version)

```
 Data collection & filtering
        │
 1. PRETRAINING ─ next-token prediction on 10–40T tokens (web, code, books, papers, math)
        │
 2. MID-TRAINING / ANNEALING ─ higher-quality mix near the end: code, math, synthetic
        │                       reasoning, long-context documents (context extension)
        │
 3. SFT (supervised fine-tuning) ─ instruction/response pairs, tool-use traces,
        │                           chain-of-thought, often distilled from a bigger model
        │
 4. PREFERENCE TUNING ─ RLHF (reward model + PPO) or DPO-family (direct preference)
        │
 5. RL WITH VERIFIABLE REWARDS (RLVR) ─ reward = tests pass / answer correct /
        │                                 environment goal reached (GRPO, PPO variants)
        │                                 → creates "reasoning"/"thinking" behaviour
        │                                 → agentic RL in sandboxed environments (SWE tasks)
        │
 6. SAFETY TRAINING ─ refusals, constitution/spec-based training, red-team data
        │
 7. EVALUATION & RELEASE ─ benchmark suites, red-teaming, model card
```

What's new since 2023:

- **Stage 5 is the big one.** DeepSeek-R1 (Jan 2025) showed publicly that RL on verifiable problems produces long chain-of-thought reasoning. Coding models are now trained with RL in thousands of sandboxed repos where the reward is "do the hidden tests pass?"
- **Mid-training** became a named stage: labs anneal on curated high-quality and synthetic data and extend context at the end of pretraining.
- **Synthetic data everywhere.** Bigger models generate, rewrite and grade training data for smaller ones (distillation). Most open SFT data today is at least partly synthetic.
- **MoE architectures** (DeepSeek-V3, Qwen3, Kimi K2, GLM) are standard. You train many expert sub-networks with a router, so compute per token stays low.
- **Efficiency tricks:** FP8 (and now FP4) training, multi-token prediction, MLA (multi-head latent attention, which shrinks the KV cache), hybrid linear/full attention.
- **Scaling-law thinking changed.** Chinchilla (2022) said ~20 tokens per parameter was compute-optimal. Today small models are deliberately "over-trained" (e.g. 15–40T tokens for 8–30B models) because inference cost dominates over the model's lifetime.

## 2. What you can realistically do

| Activity | Feasible for you? | Rough cost |
|---|---|---|
| Pretrain a competitive model from scratch | **No.** Frontier open models use tens of thousands of GPUs for months | $10M–$100M+ |
| Pretrain a small learning model (nanochat-style, ~0.5–2B) | Yes, as a learning exercise | ~$100–$1,000 of rented GPU time |
| Continued pretraining on your codebase | Rarely worth it; risky (catastrophic forgetting) | $1K–$50K |
| **LoRA/QLoRA SFT** on your conventions, internal APIs, style | **Yes**, the main lever if you fine-tune at all | Tens to a few thousand $ of GPU time |
| DPO on preference pairs (accepted vs. rejected suggestions) | Yes, once you have usage data | Similar to SFT |
| RLVR on your repos with tests as reward | Advanced, but possible with open tooling (TRL, verl, OpenRLHF) | $1K–$50K+ |
| Distill a big model into a small autocomplete model | Possible | $1K–$10K |

**Order of operations:** prompt and context engineering → better tools → retrieval → *then* fine-tune. Fine-tuning is for *behaviour and format*. Retrieval is for *knowledge that changes*.

Back-of-envelope pretraining cost (to show why not): training FLOPs ≈ 6 × params × tokens. A 7B model on 2T tokens is about 8.4×10²² FLOPs. At roughly 400 TFLOP/s effective per H100 (about 40% utilisation) that's about 58,000 GPU-hours, or **$120K–$230K** at $2–4/GPU-hr. It would also be far worse than free open models trained on 15T+ tokens.

## 3. Key papers and reports

**Foundations (if you missed them)**
- InstructGPT / RLHF (2022): https://arxiv.org/abs/2203.02155
- Chinchilla scaling laws (2022): https://arxiv.org/abs/2203.15556
- Constitutional AI (2022): https://arxiv.org/abs/2212.08073
- DPO: Direct Preference Optimization (2023): https://arxiv.org/abs/2305.18290
- LoRA (2021): https://arxiv.org/abs/2106.09685 · QLoRA (2023): https://arxiv.org/abs/2305.14314

**The modern era. Read these technical reports.**
- The Llama 3 Herd of Models (2024). The most complete public description of a full pipeline: https://arxiv.org/abs/2407.21783
- DeepSeek-V3 Technical Report (Dec 2024). MoE, FP8 training, MLA, multi-token prediction: https://arxiv.org/abs/2412.19437
- DeepSeek-R1 (Jan 2025). RL produces reasoning: https://arxiv.org/abs/2501.12948
- DeepSeekMath. Introduced GRPO, now the default RL algorithm: https://arxiv.org/abs/2402.03300
- Qwen3 Technical Report (2025): https://arxiv.org/abs/2505.09388
- Kimi K2: Open Agentic Intelligence (2025). Agentic post-training at scale: https://arxiv.org/abs/2507.20534
- Tülu 3 (AI2). A fully open post-training recipe with data and code: https://arxiv.org/abs/2411.15124
- OLMo 2 / OLMo 3 (AI2). Fully open models: data, code, checkpoints. https://allenai.org/olmo
- Nemotron-CC (NVIDIA). How data quality filtering is done at scale: https://arxiv.org/abs/2412.02595

**Books, courses and hands-on material**
- **Hugging Face: The Smol Training Playbook** (2025). End-to-end, practical guide to how a modern small model is actually trained: https://huggingface.co/spaces/HuggingFaceTB/smol-training-playbook
- **Hugging Face: The Ultra-Scale Playbook.** Distributed training (data, tensor, pipeline, expert parallelism): https://huggingface.co/spaces/nanotron/ultrascale-playbook
- **Andrej Karpathy: nanochat.** Train a tiny ChatGPT end-to-end (pretrain, SFT, RL, serve) for about $100: https://github.com/karpathy/nanochat
- **Karpathy: "Deep Dive into LLMs like ChatGPT"** (YouTube, 2025, about 3.5 h). The best single overview video.
- **Nathan Lambert: *The RLHF Book*** (free online): https://rlhfbook.com
- **Sebastian Raschka: *Build a Large Language Model (From Scratch)*** and his newsletter (architecture comparisons, reasoning-model surveys): https://magazine.sebastianraschka.com

**Fine-tuning tooling**
- Hugging Face TRL (SFT, DPO, GRPO): https://github.com/huggingface/trl
- Unsloth (fast, low-memory LoRA): https://unsloth.ai
- Axolotl: https://github.com/axolotl-ai-cloud/axolotl
- verl (RL at scale, ByteDance): https://github.com/volcengine/verl
- SWE-smith / SWE-Gym (generate coding-agent training environments): https://github.com/SWE-bench/SWE-smith
