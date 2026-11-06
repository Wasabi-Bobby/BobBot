# 07: Master Reading List (Ranked)

✅ = read first · ◐ = read when you reach that topic · ○ = reference / deep dive

## Tier 1: the essential dozen (one or two weekends)

| | Item | Why | Link |
|---|---|---|---|
| ✅ | Karpathy: "Deep Dive into LLMs like ChatGPT" (video, 2025) | The whole modern pipeline in one sitting | YouTube (search the title) |
| ✅ | Anthropic: Building effective agents | How agents are actually structured | https://www.anthropic.com/engineering/building-effective-agents |
| ✅ | Anthropic: Effective context engineering for AI agents | The core skill of 2025–26 | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents |
| ✅ | Anthropic: Writing effective tools for agents | Tool design = quality | https://www.anthropic.com/engineering/writing-tools-for-agents |
| ✅ | Chip Huyen: *AI Engineering* (book, 2025) | Evals, RAG, agents, serving, cost | O'Reilly |
| ✅ | DeepSeek-R1 paper | How RL created reasoning models | https://arxiv.org/abs/2501.12948 |
| ✅ | OWASP Top 10 for LLM Apps 2026 | Security baseline | https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/ |
| ✅ | Simon Willison: The lethal trifecta | The key agent-security idea | https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/ |
| ✅ | Model Context Protocol docs | The tool standard | https://modelcontextprotocol.io |
| ✅ | vLLM docs: quickstart, OpenAI server, quantization, prefix caching | You will run this | https://docs.vllm.ai |
| ✅ | Hamel Husain: Your AI product needs evals | Why and how to build evals | https://hamel.dev/blog/posts/evals/ |
| ✅ | OpenAI Codex CLI or OpenHands source | See a real harness | https://github.com/openai/codex · https://github.com/All-Hands-AI/OpenHands |

## Tier 2: by topic

**Building assistants and agents**
- ◐ Claude Code docs (permissions, hooks, sub-agents, MCP): https://docs.claude.com/en/docs/claude-code/overview
- ◐ Aider docs (edit formats, repo map, leaderboards): https://aider.chat/docs/
- ◐ Cline: https://github.com/cline/cline · Continue: https://github.com/continuedev/continue · opencode: https://github.com/sst/opencode
- ◐ AGENTS.md convention: https://agents.md
- ◐ SWE-bench: https://www.swebench.com · Terminal-Bench: https://www.tbench.ai

**Training**
- ◐ HF Smol Training Playbook: https://huggingface.co/spaces/HuggingFaceTB/smol-training-playbook
- ◐ Karpathy nanochat (hands-on, ~$100): https://github.com/karpathy/nanochat
- ◐ Llama 3 Herd of Models: https://arxiv.org/abs/2407.21783
- ◐ DeepSeek-V3 report: https://arxiv.org/abs/2412.19437
- ◐ Qwen3 report: https://arxiv.org/abs/2505.09388
- ◐ Kimi K2 report: https://arxiv.org/abs/2507.20534
- ◐ Tülu 3 (open post-training recipe): https://arxiv.org/abs/2411.15124
- ◐ The RLHF Book (Nathan Lambert): https://rlhfbook.com
- ◐ Sebastian Raschka newsletter: https://magazine.sebastianraschka.com

**Data**
- ◐ FineWeb blog post: https://huggingface.co/spaces/HuggingFaceFW/blogpost-fineweb-v1
- ◐ Common Pile paper: https://arxiv.org/abs/2506.05209
- ◐ StarCoder2 / The Stack v2 paper: https://arxiv.org/abs/2402.19173
- ◐ Data Provenance Initiative: https://www.dataprovenance.org

**Security**
- ◐ OWASP Agentic Top 10 (Dec 2025): https://genai.owasp.org/2025/12/09/owasp-genai-security-project-releases-top-10-risks-and-mitigations-for-agentic-ai-security/
- ◐ OWASP Agent Control Standard: https://github.com/GenAI-Security-Project/agent-control-standard
- ◐ Design Patterns for Securing LLM Agents: https://arxiv.org/abs/2506.08837
- ◐ CaMeL: Defeating Prompt Injections by Design: https://arxiv.org/abs/2503.18813
- ◐ Anthropic: Claude Code sandboxing: https://www.anthropic.com/engineering/claude-code-sandboxing
- ◐ Anthropic: small samples can poison LLMs: https://www.anthropic.com/research/small-samples-poison
- ◐ NIST AI RMF + GenAI profile: https://www.nist.gov/itl/ai-risk-management-framework
- ◐ MITRE ATLAS: https://atlas.mitre.org

**Serving and cost**
- ◐ PagedAttention (vLLM) paper: https://arxiv.org/abs/2309.06180
- ◐ IntuitionLabs GPU pricing 2026: https://intuitionlabs.ai/articles/data-center-gpu-pricing-2026
- ◐ Pinggy self-hosted coding LLMs 2026: https://pinggy.io/blog/best_open_source_self_hosted_llms_for_coding
- ◐ Serve a local LLM to multiple users: https://www.kunalganglani.com/blog/serve-local-llm-multiple-users
- ◐ LiteLLM proxy docs: https://docs.litellm.ai

## Tier 3: reference and deep dives
- ○ HF Ultra-Scale Playbook (distributed training): https://huggingface.co/spaces/nanotron/ultrascale-playbook
- ○ DeepSeekMath (GRPO): https://arxiv.org/abs/2402.03300
- ○ InstructGPT: https://arxiv.org/abs/2203.02155 · Chinchilla: https://arxiv.org/abs/2203.15556 · Constitutional AI: https://arxiv.org/abs/2212.08073 · DPO: https://arxiv.org/abs/2305.18290
- ○ LoRA: https://arxiv.org/abs/2106.09685 · QLoRA: https://arxiv.org/abs/2305.14314
- ○ Nemotron-CC: https://arxiv.org/abs/2412.02595 · DCLM: https://arxiv.org/abs/2406.11794
- ○ Sleeper Agents: https://arxiv.org/abs/2401.05566
- ○ Tooling: TRL https://github.com/huggingface/trl · Unsloth https://unsloth.ai · Axolotl https://github.com/axolotl-ai-cloud/axolotl · verl https://github.com/volcengine/verl · SWE-smith https://github.com/SWE-bench/SWE-smith
- ○ Serving at scale: SGLang https://github.com/sgl-project/sglang · llm-d https://llm-d.ai · NVIDIA Dynamo https://github.com/ai-dynamo/dynamo
- ○ Guardrails & red-team: PurpleLlama https://github.com/meta-llama/PurpleLlama · NeMo Guardrails https://github.com/NVIDIA/NeMo-Guardrails · garak https://github.com/NVIDIA/garak · PyRIT https://github.com/Azure/PyRIT · promptfoo https://www.promptfoo.dev
- ○ Observability: Langfuse https://langfuse.com · OTel GenAI conventions https://opentelemetry.io/docs/specs/semconv/gen-ai/
- ○ EU AI Act Digital Omnibus (in force 27 Jul 2026): https://www.mondaq.com/eu-digital-omnibus-on-ai-enters-into-force/1825722

## Staying current (follow these)
- Hugging Face trending models: https://huggingface.co/models
- Artificial Analysis (independent model benchmarks and pricing): https://artificialanalysis.ai
- r/LocalLLaMA (self-hosting community, hardware and benchmarks)
- Simon Willison: https://simonwillison.net · Latent Space podcast/newsletter: https://www.latent.space · Interconnects (Nathan Lambert): https://www.interconnects.ai
