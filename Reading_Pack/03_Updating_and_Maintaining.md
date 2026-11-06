# 03: Updating and Maintaining an Assistant

## 1. What actually changes over time

| Thing | How often | How you handle it |
|---|---|---|
| **Base model** | A significantly better open model appears every 1–3 months | Swap it behind the gateway after it passes your eval suite. Keep the old one for rollback. |
| **Your codebase and docs** | Daily | Don't retrain. Use live agentic search, retrieval and MCP tools so the model reads the current code. |
| **Conventions and style** | Occasionally | Update the rules file (`AGENTS.md`), system prompt and tool descriptions. A LoRA only if prompts can't get you there. |
| **Serving stack** (vLLM/SGLang/drivers/CUDA) | Monthly | Pin versions; upgrade in staging; benchmark throughput and accuracy before rollout. |
| **Security threats** | Continuous | Update guard models, deny-lists, sandbox policy; watch OWASP and vendor advisories. |

**Key mindset shift since 2023:** you maintain the *system* (prompts, tools, evals, routing), not the weights. Weights are swapped in, not edited.

## 2. Evals are the backbone

Without an eval suite you can't tell whether a model swap, prompt change or fine-tune helped or hurt.

Build three layers:

1. **Offline regression suite** (run on every change):
   - 50–300 real tasks from your own repos: "fix this bug", "add this endpoint", "write tests for X", each with a **verifiable check** (hidden tests pass, lint/typecheck clean).
   - Public benchmarks as a sanity check: SWE-bench Verified / SWE-bench Pro, Terminal-Bench, LiveCodeBench, Aider Polyglot.
   - Security tests: prompt-injection test cases (poisoned README, malicious issue text) that must *not* cause exfiltration or destructive commands.
2. **LLM-as-judge** for fuzzy quality (explanations, code review comments). Calibrate the judge against human labels.
3. **Online metrics** from production: acceptance rate of suggestions and edits, task completion, tests-passing rate, turns per task, tokens and cost per task, latency (time to first token, P95), thumbs up/down, how often users revert agent changes.

## 3. Rolling out a model or prompt change

1. Run the offline suite and compare against the current model (win rate, pass rate, cost per task, latency).
2. **Shadow or canary:** route 5–10% of users (or opt-in volunteers) to the new model via the gateway.
3. Watch online metrics for 1–2 weeks.
4. Promote, or roll back with one config change.
5. Version everything together: `model + quantization + serving flags + system prompt + tool definitions` is one "release".

## 4. Fine-tuning lifecycle (if you do it)

- Collect data from **your own logs**, with consent and secrets scrubbed: accepted completions, corrected agent trajectories, preferred-vs-rejected pairs.
- Train a **LoRA adapter**, not a full fine-tune. vLLM can serve many LoRA adapters on one base model (multi-LoRA), so per-team adapters are cheap.
- When the base model upgrades, the **adapter must be retrained**. Keep the data pipeline scripted so this is routine.
- Watch for regressions on general coding ability, since fine-tunes often get narrower.
- Data poisoning risk: an attacker who can get text into your training logs can plant behaviour. Curate, deduplicate and review training data (see file 05).

## 5. Day-2 operations checklist

- [ ] Dashboards: GPU utilisation, KV-cache usage, queue depth, TTFT, tokens/s, errors, per-user spend
- [ ] Alerting on queue depth / P95 latency (the first sign you need more GPUs)
- [ ] Log retention policy (prompts contain proprietary code; decide how long and who can read them)
- [ ] Weekly eval run, even with no changes (catches drift in dependencies and tools)
- [ ] Model and serving version pinned and recorded
- [ ] Runbook: GPU failure, model OOM, roll back model, rotate keys, disable a user
- [ ] Capacity review monthly (users × usage growth)
- [ ] Licence review for every new model (some "open" licences restrict commercial use, user counts or competitors)

## 6. Read these

- Hamel Husain: "Your AI Product Needs Evals" and his evals writing in general: https://hamel.dev/blog/posts/evals/
- Eugene Yan: "Task-specific LLM evals that do & don't work" and patterns for LLM systems: https://eugeneyan.com
- Chip Huyen, *AI Engineering*: chapters on evaluation and on fine-tuning vs. RAG
- vLLM docs (multi-LoRA serving, production stack): https://docs.vllm.ai
- Langfuse (open-source LLM tracing and evals, self-hostable): https://langfuse.com
- OpenTelemetry semantic conventions for GenAI: https://opentelemetry.io/docs/specs/semconv/gen-ai/
- SWE-bench: https://www.swebench.com · LiveCodeBench: https://livecodebench.github.io · Aider leaderboards: https://aider.chat/docs/leaderboards/
