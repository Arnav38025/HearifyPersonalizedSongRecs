"""Similarity: turn feature vectors into a ranking with reasons.

Tempo uses a log-ratio distance that treats half/double time as close (70 BPM
and 140 BPM feel related). Key uses circle-of-fifths distance plus a mode
penalty. Energy, brightness, and timbre are z-scored across the candidate pool
so every component speaks the same language before weighting.
"""

from __future__ import annotations

import math

import numpy as np

WEIGHTS = {"tempo": 0.30, "key": 0.25, "timbre": 0.25, "energy": 0.10, "brightness": 0.10}
COMPONENT_NAMES = tuple(WEIGHTS)

# Named starting points for the same five measurements. They are deliberately
# ordinary weight dictionaries, so the UI, CLI, and tests all share one path.
WEIGHT_PRESETS = {
    "Balanced": dict(WEIGHTS),
    "DJ transition": {"tempo": 0.40, "key": 0.35, "timbre": 0.10, "energy": 0.10, "brightness": 0.05},
    "Texture first": {"tempo": 0.15, "key": 0.10, "timbre": 0.50, "energy": 0.10, "brightness": 0.15},
    "Mood & energy": {"tempo": 0.20, "key": 0.20, "timbre": 0.15, "energy": 0.30, "brightness": 0.15},
}


def normalize_weights(weights: dict | None = None) -> dict[str, float]:
    """Validate component weights and scale them to sum to one.

    Missing components count as zero when a caller supplies a custom mix;
    unknown names, negatives, non-finite values, and an all-zero mix are
    errors rather than silently producing a misleading ranking.
    """
    if weights is None:
        return dict(WEIGHTS)
    unknown = set(weights) - set(COMPONENT_NAMES)
    if unknown:
        raise ValueError(f"unknown similarity component(s): {', '.join(sorted(unknown))}")
    cleaned = {}
    for name in COMPONENT_NAMES:
        value = float(weights.get(name, 0.0))
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} weight must be a finite, non-negative number")
        cleaned[name] = value
    total = sum(cleaned.values())
    if total <= 0:
        raise ValueError("at least one similarity weight must be positive")
    return {name: value / total for name, value in cleaned.items()}


def weighted_distance(comps: dict[str, float], weights: dict | None = None) -> float:
    mix = normalize_weights(weights)
    return sum(mix[name] * min(max(float(comps[name]), 0.0), 1.0) for name in COMPONENT_NAMES)


def score_breakdown(comps: dict[str, float], weights: dict | None = None) -> dict[str, dict[str, float]]:
    """Explain a score in auditable parts.

    ``share_of_distance`` answers "what is pulling this match away from the
    seed?" It is zero for an identical vector, avoiding a fake culprit.
    """
    mix = normalize_weights(weights)
    total = weighted_distance(comps, mix)
    out = {}
    for name in COMPONENT_NAMES:
        distance = min(max(float(comps[name]), 0.0), 1.0)
        contribution = mix[name] * distance
        out[name] = {
            "distance": distance,
            "closeness": 1.0 - distance,
            "weight": mix[name],
            "weighted_distance": contribution,
            "share_of_distance": contribution / total if total else 0.0,
        }
    return out


def tempo_distance(t1: float, t2: float) -> float:
    """0..1. Octave-equivalent tempos score 0 (70 vs 140 BPM)."""
    if t1 <= 0 or t2 <= 0:
        return 1.0
    ratio = math.log2(t1 / t2)
    wrapped = min(abs(ratio - k) for k in (-1, 0, 1))
    return min(wrapped * 2.0, 1.0)


def _fifths_position(tonic: int) -> int:
    return (tonic * 7) % 12


def key_distance(a: dict, b: dict) -> float:
    """0..1 from circle-of-fifths distance plus a mode-mismatch penalty."""
    d = abs(_fifths_position(a["key_tonic"]) - _fifths_position(b["key_tonic"]))
    d = min(d, 12 - d)
    score = (d / 6.0) * 0.7
    if a["key_mode"] != b["key_mode"]:
        score += 0.3
    return min(score, 1.0)


def _z(value, mean, std):
    """Elementwise z-score; works for scalars and arrays (zero std -> 1)."""
    denom = np.where(np.asarray(std) > 1e-9, std, 1.0)
    return (np.asarray(value) - np.asarray(mean)) / denom


def _capped_z_diff(z1: float, z2: float) -> float:
    return min(abs(z1 - z2) / 3.0, 1.0)


class PoolStats:
    """Per-feature mean/std across a candidate pool, for z-scoring."""

    def __init__(self, vectors: list[dict]):
        self.energy_mean = float(np.mean([v["energy"] for v in vectors]))
        self.energy_std = float(np.std([v["energy"] for v in vectors]))
        self.bright_mean = float(np.mean([v["brightness"] for v in vectors]))
        self.bright_std = float(np.std([v["brightness"] for v in vectors]))
        mfcc_mean = np.array([v["mfcc_mean"] for v in vectors])
        mfcc_std = np.array([v["mfcc_std"] for v in vectors])
        self.mfcc_mean_mean = mfcc_mean.mean(axis=0)
        self.mfcc_mean_std = mfcc_mean.std(axis=0)
        self.mfcc_std_mean = mfcc_std.mean(axis=0)
        self.mfcc_std_std = mfcc_std.std(axis=0)

    def timbre_distance(self, a: dict, b: dict) -> float:
        """0..1 Euclidean distance over standardized MFCC means and stds."""
        a_mean = _z(np.array(a["mfcc_mean"]), self.mfcc_mean_mean, self.mfcc_mean_std)
        b_mean = _z(np.array(b["mfcc_mean"]), self.mfcc_mean_mean, self.mfcc_mean_std)
        a_std = _z(np.array(a["mfcc_std"]), self.mfcc_std_mean, self.mfcc_std_std)
        b_std = _z(np.array(b["mfcc_std"]), self.mfcc_std_mean, self.mfcc_std_std)
        d_mean = float(np.linalg.norm(a_mean - b_mean)) / math.sqrt(13)
        d_std = float(np.linalg.norm(a_std - b_std)) / math.sqrt(13)
        return min(((d_mean + 0.5 * d_std) / 1.5) / 3.0, 1.0)


def components(seed: dict, cand: dict, stats: PoolStats) -> dict[str, float]:
    return {
        "tempo": tempo_distance(seed["tempo"], cand["tempo"]),
        "key": key_distance(seed, cand),
        "timbre": stats.timbre_distance(seed, cand),
        "energy": _capped_z_diff(
            _z(seed["energy"], stats.energy_mean, stats.energy_std),
            _z(cand["energy"], stats.energy_mean, stats.energy_std),
        ),
        "brightness": _capped_z_diff(
            _z(seed["brightness"], stats.bright_mean, stats.bright_std),
            _z(cand["brightness"], stats.bright_mean, stats.bright_std),
        ),
    }


def match_score(
    seed: dict, cand: dict, stats: PoolStats, weights: dict | None = None
) -> tuple[float, dict[str, float]]:
    """Return (0-100 match score, per-component distances). Identical = 100."""
    comps = components(seed, cand, stats)
    return 100.0 / (1.0 + 2.0 * weighted_distance(comps, weights)), comps


def _artist_name(track) -> str:
    artist = getattr(track, "artist", None)
    if artist is None and isinstance(track, dict):
        artist = track.get("artistName") or track.get("artist")
    return str(artist or "").strip().casefold()


def rank(
    seed: dict,
    candidates: list[tuple[dict, dict]],
    weights: dict | None = None,
    diversity: float = 0.0,
    limit: int | None = None,
    max_per_artist: int | None = None,
) -> list[tuple[dict, dict, float, dict]]:
    """Rank (track, features) pairs against the seed.

    With ``diversity=0`` this is plain relevance ranking. Above zero it uses
    maximal marginal relevance (MMR): each next song must be close to the
    seed *and* add something the songs already selected do not. Candidate to
    candidate distance uses the exact same measurements and pool z-scores as
    the headline score. ``max_per_artist`` is a hard cap applied during
    selection, not a cosmetic filter afterwards, so capped slots backfill.
    """
    if not candidates:
        return []
    if limit is not None and limit <= 0:
        return []
    if max_per_artist is not None and max_per_artist <= 0:
        raise ValueError("max_per_artist must be positive")
    diversity = float(diversity)
    if not math.isfinite(diversity) or not 0.0 <= diversity <= 0.8:
        raise ValueError("diversity must be between 0 and 0.8")
    mix = normalize_weights(weights)
    stats = PoolStats([seed] + [feat for _, feat in candidates])
    remaining = [
        (track, feat, *match_score(seed, feat, stats, mix))
        for track, feat in candidates
    ]
    remaining.sort(key=lambda item: item[2], reverse=True)
    if diversity == 0 and max_per_artist is None:
        return remaining[:limit] if limit is not None else remaining

    selected: list[tuple[dict, dict, float, dict]] = []
    artist_counts: dict[str, int] = {}
    # Cache symmetric candidate similarities; pools are small, but MMR would
    # otherwise recompute the same MFCC distances on every selection round.
    pair_similarity: dict[tuple[int, int], float] = {}
    ids = {id(item): i for i, item in enumerate(remaining)}

    def similarity_between(a, b) -> float:
        key = tuple(sorted((ids[id(a)], ids[id(b)])))
        if key not in pair_similarity:
            distance = weighted_distance(components(a[1], b[1], stats), mix)
            pair_similarity[key] = 1.0 - min(max(distance, 0.0), 1.0)
        return pair_similarity[key]

    while remaining and (limit is None or len(selected) < limit):
        eligible = [
            item for item in remaining
            if max_per_artist is None
            or not _artist_name(item[0])
            or artist_counts.get(_artist_name(item[0]), 0) < max_per_artist
        ]
        if not eligible:
            break
        if not selected or diversity == 0:
            chosen = eligible[0]
        else:
            def mmr(item):
                relevance = item[2] / 100.0
                redundancy = max(similarity_between(item, other) for other in selected)
                return (1.0 - diversity) * relevance - diversity * redundancy

            chosen = max(eligible, key=lambda item: (mmr(item), item[2]))
        selected.append(chosen)
        remaining.remove(chosen)
        if _artist_name(chosen[0]):
            name = _artist_name(chosen[0])
            artist_counts[name] = artist_counts.get(name, 0) + 1
    return selected


def sequence_tracks(seed: dict, ranked: list, weights: dict | None = None) -> list:
    """Order matches as a smooth listening sequence, starting at the seed.

    Greedy nearest-neighbour over the same weighted audio distance. This is
    intentionally not the relevance order: a playlist should avoid jarring
    jumps between neighbouring songs even when both resemble the seed.
    """
    if not ranked:
        return []
    mix = normalize_weights(weights)
    stats = PoolStats([seed] + [item[1] for item in ranked])
    remaining = list(ranked)
    current = seed
    ordered = []
    while remaining:
        chosen = min(
            remaining,
            key=lambda item: weighted_distance(components(current, item[1], stats), mix),
        )
        ordered.append(chosen)
        remaining.remove(chosen)
        current = chosen[1]
    return ordered


_CAMELOT = {
    "major": {0: 8, 7: 9, 2: 10, 9: 11, 4: 12, 11: 1, 6: 2, 1: 3, 8: 4, 3: 5, 10: 6, 5: 7},
    "minor": {9: 8, 4: 9, 11: 10, 6: 11, 1: 12, 8: 1, 3: 2, 10: 3, 5: 4, 0: 5, 7: 6, 2: 7},
}


def camelot_code(feat: dict) -> str:
    """Camelot-wheel code (for example C major = 8B, A minor = 8A)."""
    mode = feat.get("key_mode")
    if mode not in _CAMELOT:
        raise ValueError("key_mode must be 'major' or 'minor'")
    return f"{_CAMELOT[mode][int(feat['key_tonic']) % 12]}{'B' if mode == 'major' else 'A'}"


def harmonic_relation(seed: dict, cand: dict) -> str:
    """Plain-language Camelot relationship between two estimated keys."""
    a, b = camelot_code(seed), camelot_code(cand)
    if a == b:
        return "same Camelot key"
    number_a, number_b = int(a[:-1]), int(b[:-1])
    if number_a == number_b:
        return "relative major/minor"
    step = min((number_a - number_b) % 12, (number_b - number_a) % 12)
    if step == 1 and a[-1] == b[-1]:
        return "adjacent Camelot key"
    return "harmonically distant"


def tempo_transition(seed_bpm: float, cand_bpm: float) -> dict:
    """Smallest tempo adjustment, allowing half/double-time mixing."""
    if seed_bpm <= 0 or cand_bpm <= 0:
        raise ValueError("tempos must be positive")
    multiplier = min((0.5, 1.0, 2.0), key=lambda m: abs(math.log2(seed_bpm / (cand_bpm * m))))
    adjusted = cand_bpm * multiplier
    return {
        "multiplier": multiplier,
        "adjusted_bpm": adjusted,
        "percent_change": (seed_bpm / adjusted - 1.0) * 100.0,
        "label": {0.5: "half-time", 1.0: "same tempo range", 2.0: "double-time"}[multiplier],
    }

def explain(seed: dict, cand: dict, comps: dict[str, float]) -> list[str]:
    """Human-readable reasons, closest components first."""
    reasons = []
    if comps["tempo"] < 0.15:
        reasons.append(f"tempo nearly identical ({seed['tempo']:.0f} vs {cand['tempo']:.0f} BPM)")
    elif comps["tempo"] < 0.35:
        reasons.append(f"tempo close ({seed['tempo']:.0f} vs {cand['tempo']:.0f} BPM)")
    if seed["key"] == cand["key"]:
        reasons.append(f"same key ({seed['key']})")
    elif comps["key"] < 0.3:
        reasons.append(f"neighboring key ({seed['key']} vs {cand['key']})")
    if comps["energy"] < 0.3:
        reasons.append("similar energy")
    if comps["brightness"] < 0.3:
        reasons.append("similar brightness")
    if comps["timbre"] < 0.3:
        reasons.append("similar texture")
    if not reasons:
        reasons.append("closest overall match in the pool")
    return reasons
