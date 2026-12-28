# Methodology and interpretation

## Experimental unit

An attempt is one model execution against one task under a declared evaluation configuration. The data format keeps task ID, model identifier, category and trial index separate so repeated observations remain visible.

A meaningful comparison should also record the model version, prompt/system configuration, tool permissions, sampling parameters, evaluator version, task-set revision and execution environment. Those fields are not required by the minimal schema in this first version, so teams should keep them in a companion manifest.

## Metrics

### Pass rate and Wilson interval

Pass rate is the number of passing attempts divided by all attempts in the group. The report includes a 95% Wilson score interval, which behaves better than a naive normal interval for small samples and proportions near zero or one.

The interval assumes Bernoulli observations. Repeated attempts on a shared task are often correlated; therefore this implementation labels the interval descriptive and does not claim cluster-adjusted uncertainty.

### pass@k

For a task with n sampled attempts and c passing attempts, the unbiased estimator is:

```text
pass@k = 1 - C(n-c, k) / C(n, k)
```

It is computed per task only when at least k attempts exist, then averaged over eligible tasks. It is not calculated by pooling all tasks into one large attempt bucket.

### Instability

A task is marked unstable for a model when at least one observed attempt passed and at least one failed. This is a compact diagnostic, not a complete variance decomposition. The number of attempts per task should always be examined alongside it.

### Mean score interval

When numeric scores are present, the tool reports their mean and a deterministic percentile bootstrap interval. This resamples individual observed scores. Where repeated scores are clustered by task, a task-level or hierarchical bootstrap is more appropriate.

## Recommended evaluation protocol

1. Freeze the task set and evaluator version before comparing systems.
2. Predeclare the number of attempts and sampling configuration.
3. Preserve raw attempt-level results; do not store only aggregates.
4. Report per-task outcomes and category breakdowns, not only an overall score.
5. Investigate tasks with inconsistent outcomes and rerun only under a documented protocol.
6. Keep model identity, prompt, tools, environment and evaluator changes versioned.
7. Include human review for ambiguous or high-impact judgments.

## Limitations

This package analyses supplied outcomes; it does not execute model code or independently verify grader correctness. It cannot establish that a benchmark measures the intended skill, detect every form of reward hacking, or infer causal differences between model versions. A score is not evidence of reliability without a defensible task set and evaluation protocol.

All records in `examples/synthetic_attempts.jsonl` are synthetic demonstration data, not results from actual model evaluations.
