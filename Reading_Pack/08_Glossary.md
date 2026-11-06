# 08: Glossary (What's New Since ~2023)

**A2A (Agent2Agent):** Protocol (originally Google's) for agents to talk to other agents.
**Agent / agentic:** A model running in a loop that calls tools until a goal is met, rather than answering once.
**AGENTS.md / CLAUDE.md:** A markdown file in a repo giving the coding agent project rules, commands and conventions.
**AI gateway:** A proxy in front of models handling auth, quotas, routing, logging (e.g. LiteLLM).
**AWQ / GPTQ / GGUF:** Weight-quantization formats. GGUF is llama.cpp's; AWQ/GPTQ are common in vLLM.
**Compaction:** Summarising old conversation turns so a long agent session fits in context.
**Context engineering:** Deliberately choosing what goes into the model's context window (successor to "prompt engineering").
**Continuous batching:** Server technique of adding and removing requests from a GPU batch every step; the core of vLLM-class throughput.
**Disaggregated prefill/decode:** Running prompt processing and token generation on different GPUs at large scale.
**Distillation:** Training a smaller model on a bigger model's outputs.
**DPO:** Direct Preference Optimization; preference tuning without a separate reward model.
**FIM (fill-in-the-middle):** Training/inference mode for code autocomplete (prefix + suffix → middle).
**FP8 / FP4 / NVFP4 / MXFP4:** Low-precision number formats supported by Hopper/Blackwell GPUs; halve or quarter memory versus BF16.
**GRPO:** Group Relative Policy Optimization (DeepSeek); RL algorithm without a value model, standard for reasoning RL.
**Guardian agent / guard model:** A separate model or policy engine that inspects and blocks an agent's actions (e.g. Llama Guard; OWASP ACS).
**Hybrid / linear attention:** Architectures mixing full attention with cheaper linear layers (e.g. DeltaNet, Mamba-style) to shrink KV cache at long context.
**Indirect prompt injection:** Malicious instructions hidden in content the agent reads (files, web pages, issues), not typed by the user.
**KV cache:** Stored attention keys/values for each token in context; the main memory cost of long contexts and many users.
**Lethal trifecta:** Private data + untrusted content + external communication in one agent session. Avoid it.
**LoRA / QLoRA:** Low-rank adapters; cheap fine-tuning that trains small add-on matrices (QLoRA: on a 4-bit base).
**MCP (Model Context Protocol):** Open standard for connecting tools, data and prompts to AI apps.
**Mid-training / annealing:** Late pretraining stage on curated, high-quality, long-context data.
**MLA (multi-head latent attention):** DeepSeek's attention variant that compresses the KV cache.
**MoE (Mixture of Experts):** Model with many expert sub-networks; only a few activate per token (e.g. "320B total / 18B active").
**MTP (multi-token prediction):** Training to predict several future tokens; also enables speculative decoding.
**Open-weight:** Weights downloadable; not necessarily open data/code, and the licence may restrict use.
**PagedAttention:** vLLM's virtual-memory-style KV-cache management.
**Prefix caching:** Reusing KV cache for shared prompt prefixes (system prompt, repo context) across requests.
**Reasoning / thinking model:** Model trained (usually with RL) to produce a long hidden or visible chain of thought before answering.
**RLVR:** Reinforcement learning from verifiable rewards (tests pass, answer correct).
**Skills:** Packaged instructions and scripts an agent loads on demand for specific tasks.
**Slopsquatting:** Attackers registering package names that LLMs commonly hallucinate.
**Speculative decoding:** A small draft model (or MTP head) proposes tokens the big model verifies in parallel; faster generation.
**Sub-agent:** A child agent with its own fresh context, spawned for a side task.
**SWE-bench (Verified / Pro):** Benchmarks of real GitHub issues an agent must fix so hidden tests pass.
**Terminal-Bench:** Benchmark of agent tasks in a real terminal.
**TTFT:** Time to first token, the latency users feel.
