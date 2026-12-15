"""Portable exports for a ranked result set.

CSV/JSON keep the measurements and score breakdown for later analysis;
Markdown is for sharing; M3U points at the public 30-second previews and is
labelled that way, because pretending those are full tracks would be wrong.
"""

from __future__ import annotations

import csv
import io
import json

from . import similarity

FORMATS = ("csv", "json", "markdown", "m3u")


def result_rows(ranked: list, weights: dict | None = None) -> list[dict]:
    rows = []
    for position, (track, feat, score, comps) in enumerate(ranked, 1):
        breakdown = similarity.score_breakdown(comps, weights)
        row = {
            "rank": position,
            "title": getattr(track, "title", ""),
            "artist": getattr(track, "artist", ""),
            "album": getattr(track, "album", ""),
            "genre": getattr(track, "genre", ""),
            "match_percent": round(float(score), 2),
            "tempo_bpm": feat.get("tempo"),
            "key": feat.get("key"),
            "camelot": similarity.camelot_code(feat),
            "energy": feat.get("energy"),
            "brightness_hz": feat.get("brightness"),
            "apple_music_url": getattr(track, "store_url", ""),
            "preview_url": getattr(track, "preview_url", "") or "",
        }
        for name, part in breakdown.items():
            row[f"{name}_closeness"] = round(part["closeness"], 4)
            row[f"{name}_share_of_distance"] = round(part["share_of_distance"], 4)
        rows.append(row)
    return rows


def export_results(ranked: list, fmt: str, weights: dict | None = None) -> str:
    fmt = fmt.lower()
    if fmt not in FORMATS:
        raise ValueError(f"format must be one of: {', '.join(FORMATS)}")
    rows = result_rows(ranked, weights)
    if fmt == "json":
        return json.dumps({"results": rows}, indent=2, ensure_ascii=False) + "\n"
    if fmt == "csv":
        if not rows:
            return ""
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
        return out.getvalue()
    if fmt == "markdown":
        lines = ["# hearlike matches", "", "| # | Song | Artist | Match | BPM | Key | Camelot |", "|---:|---|---|---:|---:|---|---|"]
        for r in rows:
            title = str(r["title"]).replace("|", "\\|")
            if r["apple_music_url"]:
                title = f"[{title}]({r['apple_music_url']})"
            lines.append(f"| {r['rank']} | {title} | {str(r['artist']).replace('|','')} | {r['match_percent']:.0f}% | {r['tempo_bpm']:.0f} | {r['key']} | {r['camelot']} |")
        return "\n".join(lines) + "\n"
    lines = ["#EXTM3U", "# hearlike public 30-second previews (not full tracks)"]
    for r in rows:
        if r["preview_url"]:
            lines += [f"#EXTINF:30,{r['artist']} - {r['title']}", r["preview_url"]]
    return "\n".join(lines) + "\n"
