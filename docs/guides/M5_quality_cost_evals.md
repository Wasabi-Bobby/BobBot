# M5 Guide: Quality, Speed and Cost Evals

**What you're building:** a small, reproducible benchmark that answers *which local model
should a 10-person team run, how good is it at real tasks, how fast is it, and what does it
cost per task?*

---

## How others do it

### SWE-bench · [swebench.com](https://www.swebench.com/) · [github.com/SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench)

**What they did:** real GitHub issues paired with the PR that fixed them. The agent gets the
repo and issue text; success = the hidden tests from the fix pass (*FAIL_TO_PASS*) and
existing tests still pass (*PASS_TO_PASS*). Each task runs in its own Docker image.
"Verified" is a human-checked 500-task subset.
**Apply to BobBot:** use the same two test sets per task. Your tasks are smaller (single
file, minutes not hours), but the *FAIL_TO_PASS + PASS_TO_PASS* structure is the credible
standard. Running a few SWE-bench Lite tasks is optional, since local models will be slow.

### Aider Polyglot benchmark · [github.com/Aider-AI/polyglot-benchmark](https://github.com/Aider-AI/polyglot-benchmark) · [leaderboards](https://aider.chat/docs/leaderboards/)

**What they did:** 225 hard Exercism exercises across six languages. The model gets two
attempts, seeing test failures after the first. They report pass rate and cost per run.
**Apply to BobBot:** borrow the **two-attempt** protocol (it measures whether the agent uses
test feedback, which your loop should) and the habit of reporting cost alongside score.

### EvalPlus · [github.com/evalplus/evalplus](https://github.com/evalplus/evalplus)

**What they did:** HumanEval and MBPP with ~80× more tests per problem, because the original
tests were too weak and over-reported correctness.
**Apply to BobBot:** write **more than one test per task**, including edge cases, or
sloppy solutions will pass. Mention this in your methodology.

### mini-SWE-agent as a harness · [github.com/SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent)

**What they did:** a minimal agent that runs SWE-bench via swappable Docker environments,
and they publish trajectories.
**Apply to BobBot:** their batch runner is a good reference for running many tasks in
parallel containers and saving one trajectory per task.

### Measuring speed: Ollama response stats · [Ollama API docs](https://docs.ollama.com/)

**What they provide:** every response includes `prompt_eval_count`, `prompt_eval_duration`,
`eval_count`, `eval_duration` (nanoseconds).
**Apply to BobBot:** decode speed = `eval_count / (eval_duration / 1e9)`; prompt
processing speed likewise. Your M2 traces already capture these, so aggregate per model:
median tokens/s, total tokens per task, seconds per task.

### Artificial Analysis methodology · [artificialanalysis.ai](https://artificialanalysis.ai/)

**What they do:** independent comparisons of models on quality, output speed, latency (time
to first token) and price, with published methodology.
**Apply to BobBot:** present your results the same way (quality vs speed vs cost) so
readers recognise the format. Their hosted-API prices give you the comparison column.

### Your own reading pack, file 06 (cost model)

**Apply to BobBot:** cost per task = (hardware cost ÷ 3-year hours × hours per task) +
(GPU watts × hours per task × electricity price). Compare with a hosted API:
(input tokens × price + output tokens × price) from your traces. State every assumption.

---

## Suggested task format

```text
evals/coding/tasks/fix-off-by-one-001/
├── repo/              # small project at the "broken" commit
├── task.md            # instructions the agent receives
├── tests_fail_to_pass/
└── tests_pass_to_pass/
```

## Results table to aim for

| Model | Pass rate (n=40, 3 runs) | Median tokens/s | Median s/task | Cost/task local | Cost/task hosted API |
|---|---|---|---|---|---|
| … | | | | | |

## Pitfalls

- Use the same prompt, tools, limits and context size for every model, or the comparison is unfair.
- Small task sets are noisy. Report n, repeat runs, and don't claim tiny differences matter.
- Contamination: public benchmarks may be in the model's training data. Your own fresh tasks avoid this, so say so.
