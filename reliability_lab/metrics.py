"""Statistical helpers used by Agent Reliability Lab."""

from __future__ import annotations

import random
from math import comb, sqrt
from typing import Sequence


def wilson_interval(successes: int, trials: int, z: float = 1.96) -> tuple[float, float]:
    """Return a two-sided Wilson score interval for a binomial proportion.

    The interval is descriptive when observations are correlated (for example,
    repeated attempts on the same benchmark task).
    """
    if isinstance(successes, bool) or not isinstance(successes, int):
        raise TypeError("successes must be an integer")
    if isinstance(trials, bool) or not isinstance(trials, int):
        raise TypeError("trials must be an integer")
    if trials <= 0:
        raise ValueError("trials must be greater than zero")
    if successes < 0 or successes > trials:
        raise ValueError("successes must be between zero and trials")
    if z <= 0:
        raise ValueError("z must be greater than zero")

    p_hat = successes / trials
    z2 = z * z
    denominator = 1 + z2 / trials
    centre = p_hat + z2 / (2 * trials)
    margin = z * sqrt((p_hat * (1 - p_hat) + z2 / (4 * trials)) / trials)
    return (
        max(0.0, (centre - margin) / denominator),
        min(1.0, (centre + margin) / denominator),
    )


def pass_at_k(n: int, correct: int, k: int) -> float:
    """Compute the standard unbiased pass@k estimator for one task.

    n is the number of sampled solutions, correct is the number that passed,
    and k is the number of samples allowed at evaluation time.
    """
    for name, value in (("n", n), ("correct", correct), ("k", k)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
    if n <= 0:
        raise ValueError("n must be greater than zero")
    if correct < 0 or correct > n:
        raise ValueError("correct must be between zero and n")
    if k < 1 or k > n:
        raise ValueError("k must be between one and n")
    failures = n - correct
    if failures < k:
        return 1.0
    return 1.0 - comb(failures, k) / comb(n, k)


def bootstrap_mean_interval(
    values: Sequence[float],
    confidence: float = 0.95,
    resamples: int = 2000,
    seed: int = 0,
) -> tuple[float, float]:
    """Return a percentile bootstrap interval for a sample mean.

    Resampling is deterministic for a fixed seed. This is a simple descriptive
    interval, not a substitute for a task-clustered or hierarchical analysis.
    """
    if not values:
        raise ValueError("values must not be empty")
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between zero and one")
    if resamples < 100:
        raise ValueError("resamples must be at least 100")

    observations = [float(value) for value in values]
    if any(not (-float("inf") < value < float("inf")) for value in observations):
        raise ValueError("values must be finite")

    rng = random.Random(seed)
    sample_size = len(observations)
    means = sorted(
        sum(rng.choices(observations, k=sample_size)) / sample_size
        for _ in range(resamples)
    )

    alpha = (1 - confidence) / 2

    def quantile(probability: float) -> float:
        position = probability * (len(means) - 1)
        lower_index = int(position)
        upper_index = min(lower_index + 1, len(means) - 1)
        fraction = position - lower_index
        return means[lower_index] * (1 - fraction) + means[upper_index] * fraction

    return quantile(alpha), quantile(1 - alpha)
