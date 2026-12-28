# Agent Reliability Lab

A small, dependency-free Python toolkit for analysing repeated evaluations of stochastic AI agents.

The project focuses on a question that a single benchmark score cannot answer:

> Does an agent solve a task consistently across repeated trials, or did one successful run hide unstable behaviour?

It provides:
- pass-rate estimates with Wilson confidence intervals;
- per-task pass@k estimates when enough independent trials are available;
- task-level instability counts (tasks with both passing and failing runs);
- model and category summaries;
- strict JSONL input validation and machine-readable JSON output.

## Status and provenance

This repository is being established as a public research/tooling project. Its commits reflect the actual publication and development dates. The example records are synthetic and are labelled as such; they are not measurements of commercial models or client systems.

## Quick start

Requires Python 3.10+ and uses only the standard library.

```bash
python -m unittest discover -s tests -v
python -m reliability_lab.cli analyse examples/synthetic_attempts.jsonl --k 3 --output report.json
```

The input file contains one JSON object per line:

```json
{"task_id":"task-01","model":"model-a","category":"reasoning","trial":1,"passed":true,"score":1.0}
```

Required fields: `task_id`, `model`, `category`, `trial`, and boolean `passed`. The optional `score` must be between 0 and 1.

## Interpretation cautions

A benchmark result is only as meaningful as its task set, execution protocol and grader. Wilson intervals here treat attempts as Bernoulli observations; repeated trials on the same task may be correlated, so the interval is descriptive and should not be interpreted as a cluster-adjusted confidence interval. Pass@k is computed task-by-task and averaged only across tasks with at least k observations.

This toolkit does not execute model-generated code, establish task validity, detect reward hacking, or prove that a grader measures the intended capability. Use human review and independent checks for high-stakes evaluation.

See [the methodology note](docs/methodology.md) for metric definitions and limitations.
