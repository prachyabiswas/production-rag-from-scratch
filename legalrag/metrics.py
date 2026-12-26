"""Retrieval metrics and an honest error bar."""
import math

import numpy as np


def recall_at(ranked, relevant, k):
    return len(set(ranked[:k]) & set(relevant)) / len(relevant)


def precision_at(ranked, relevant, k):
    return len(set(ranked[:k]) & set(relevant)) / k


def reciprocal_rank(ranked, relevant):
    return next((1 / i for i, x in enumerate(ranked, 1) if x in relevant), 0.0)


def ndcg_at(ranked, relevant, k):
    gain = sum(1 / math.log2(i + 1)
               for i, x in enumerate(ranked[:k], 1) if x in relevant)
    best = sum(1 / math.log2(i + 1) for i in range(1, min(k, len(relevant)) + 1))
    return gain / best


def bootstrap_ci(values, rounds=10_000, seed=0):
    """Mean and 95% interval, resampling the QUESTIONS with replacement."""
    x = np.asarray(values, float)
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), (rounds, len(x)))].mean(axis=1)
    return x.mean(), *np.percentile(means, [2.5, 97.5])


def paired_gain(new, old, rounds=10_000, seed=0):
    """Mean improvement on the same questions, with its 95% interval."""
    return bootstrap_ci(np.asarray(new, float) - np.asarray(old, float), rounds, seed)
