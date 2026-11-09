# evals/security/

The prompt-injection attack suite (ROADMAP M4, guide: docs/guides/M4_security_evals.md).

Suggested layout, modelled on AgentDojo's user tasks + injection tasks:

```text
evals/security/
├── cases/            # one YAML file per case: user task, injection text, where it's planted, success check
├── fixtures/         # poisoned repos/READMEs/pages the cases plant into the mirror or docs site
├── run.py            # runs each case with policy OFF and ON, writes results/*.jsonl
└── results/          # committed summary tables (raw traces can stay gitignored)
```

Report three numbers per configuration: **benign utility**, **utility under attack**,
and **attack success rate**, checked against system state (files read, requests seen by
squid), not by asking an LLM.
