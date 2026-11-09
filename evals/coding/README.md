# evals/coding/

Coding quality, speed and cost benchmarks (ROADMAP M5, guide: docs/guides/M5_quality_cost_evals.md).

```text
evals/coding/
├── tasks/            # one folder per task: small repo, instructions, hidden tests
├── run.py            # runs each task per model, in a sandbox, records pass/fail + tokens + time
└── results/          # per-model summary: pass rate, tokens/sec, seconds and cost per task
```

Every task must have an automatic pass/fail check (tests pass), so results are reproducible.
