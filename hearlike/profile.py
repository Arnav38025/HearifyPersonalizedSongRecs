"""Pool-level context: where the seed sits among the songs actually analyzed.

A match score alone cannot say whether a seed is typical or an outlier, or
whether the pool even contained songs in its key. These summaries are computed
only from measured feature vectors and are deliberately descriptive -- no
invented genre or mood labels.
"""

from __future__ import annotations

import statistics
from collections import Counter


def percentile_rank(value: float, values: list[float]) -> float:
    """Share of values at or below ``value``, as 0..100 (midpoint for ties)."""
    if not values:
        raise ValueError("values must not be empty")
    below = sum(v < value for v in values)
    equal = sum(v == value for v in values)
    return 100.0 * (below + equal / 2.0) / len(values)


def _summary(seed: dict, pool: list[dict], field: str) -> dict:
    values = [float(item[field]) for item in pool]
    return {
        "seed": float(seed[field]),
        "min": min(values),
        "median": statistics.median(values),
        "max": max(values),
        "seed_percentile": percentile_rank(float(seed[field]), values),
    }


def summarize_pool(seed: dict, candidates: list[dict]) -> dict:
    """Measured distribution of a candidate pool, with the seed located in it."""
    if not candidates:
        return {"count": 0, "keys": [], "mode_share": {}}
    keys = Counter(str(item.get("key") or "Unknown") for item in candidates)
    modes = Counter(str(item.get("key_mode") or "unknown") for item in candidates)
    return {
        "count": len(candidates),
        "tempo": _summary(seed, candidates, "tempo"),
        "energy": _summary(seed, candidates, "energy"),
        "brightness": _summary(seed, candidates, "brightness"),
        "keys": keys.most_common(),
        "same_key": keys.get(str(seed.get("key")), 0),
        "mode_share": {k: v / len(candidates) for k, v in sorted(modes.items())},
    }


def component_averages(ranked: list) -> dict[str, float]:
    """Average closeness (0..1) of shown matches on each component."""
    if not ranked:
        return {}
    names = ranked[0][3].keys()
    return {
        name: 1.0 - statistics.fmean(float(item[3][name]) for item in ranked)
        for name in names
    }
