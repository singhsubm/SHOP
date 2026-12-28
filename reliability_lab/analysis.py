"""Validation and aggregation for repeated agent-evaluation attempts."""

from __future__ import annotations

from collections import defaultdict
from statistics import mean
from typing import Any, Iterable, Mapping

from .metrics import bootstrap_mean_interval, pass_at_k, wilson_interval


REQUIRED_FIELDS = ("task_id", "model", "category", "trial", "passed")


def validate_attempt(record: Mapping[str, Any], row_number: int = 1) -> dict[str, Any]:
    """Validate and normalize one attempt record."""
    if not isinstance(record, Mapping):
        raise ValueError(f"row {row_number}: each JSONL value must be an object")

    missing = [field for field in REQUIRED_FIELDS if field not in record]
    if missing:
        raise ValueError(f"row {row_number}: missing required field(s): {', '.join(missing)}")

    normalized: dict[str, Any] = dict(record)
    for field in ("task_id", "model", "category"):
        value = normalized[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"row {row_number}: {field} must be a non-empty string")
        normalized[field] = value.strip()

    trial = normalized["trial"]
    if isinstance(trial, bool) or not isinstance(trial, int) or trial < 1:
        raise ValueError(f"row {row_number}: trial must be a positive integer")

    if not isinstance(normalized["passed"], bool):
        raise ValueError(f"row {row_number}: passed must be a boolean")

    if "score" in normalized and normalized["score"] is not None:
        score = normalized["score"]
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError(f"row {row_number}: score must be numeric when provided")
        if not 0 <= float(score) <= 1:
            raise ValueError(f"row {row_number}: score must be between zero and one")
        normalized["score"] = float(score)

    return normalized


def _summarize(rows: list[dict[str, Any]], k: int, seed: int) -> dict[str, Any]:
    successes = sum(row["passed"] for row in rows)
    total = len(rows)
    low, high = wilson_interval(successes, total)

    per_task: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        per_task[row["task_id"]].append(row)

    task_pass_at_k = []
    for task_id, task_rows in sorted(per_task.items()):
        n = len(task_rows)
        if n >= k:
            correct = sum(row["passed"] for row in task_rows)
            task_pass_at_k.append(pass_at_k(n, correct, k))

    unstable = []
    for task_id, task_rows in sorted(per_task.items()):
        outcomes = {row["passed"] for row in task_rows}
        if len(outcomes) > 1:
            unstable.append(task_id)

    scores = [row["score"] for row in rows if row.get("score") is not None]
    score_interval = None
    if scores:
        score_low, score_high = bootstrap_mean_interval(scores, seed=seed)
        score_interval = [score_low, score_high]

    return {
        "attempts": total,
        "successful_attempts": successes,
        "pass_rate": successes / total,
        "pass_rate_wilson_95": [low, high],
        "unique_tasks": len(per_task),
        "tasks_with_at_least_k_trials": len(task_pass_at_k),
        "mean_task_pass_at_k": mean(task_pass_at_k) if task_pass_at_k else None,
        "k": k,
        "unstable_task_count": len(unstable),
        "unstable_task_ids": unstable,
        "mean_score": mean(scores) if scores else None,
        "mean_score_bootstrap_95": score_interval,
    }


def analyze_attempts(
    records: Iterable[Mapping[str, Any]],
    k: int = 1,
    seed: int = 0,
) -> dict[str, Any]:
    """Validate records and return overall, per-model and per-category metrics."""
    normalized = [validate_attempt(record, index) for index, record in enumerate(records, 1)]
    if not normalized:
        raise ValueError("at least one attempt is required")
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be a positive integer")

    by_model: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_category: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in normalized:
        by_model[row["model"]].append(row)
        by_category[row["category"]].append(row)

    return {
        "schema_version": 1,
        "observation_count": len(normalized),
        "overall": _summarize(normalized, k, seed),
        "by_model": {
            name: _summarize(rows, k, seed)
            for name, rows in sorted(by_model.items())
        },
        "by_category": {
            name: _summarize(rows, k, seed)
            for name, rows in sorted(by_category.items())
        },
        "methodology_warnings": [
            "Wilson intervals treat attempts as Bernoulli observations; repeated trials on one task may be correlated.",
            "Task-level pass@k is averaged only over tasks with at least k observed attempts.",
            "Synthetic or convenience datasets should not be presented as real model benchmark results.",
        ],
    }
