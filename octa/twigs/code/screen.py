"""Rules side by side from the records of render_rules.py: per rule, over the pictures of the given eyes, the
mean number per circle (circles 0.6 to 1.2 mm) of vessels that stand out and of spokes among all crossings,
split by where the crossing lies in the network, and how the crossings on each kind of vessel read.

    run.sh code/screen.py RECORDS.jsonl EYES RULE [RULE ...]      (EYES like 6001,6002)
"""
from __future__ import annotations

import sys

import numpy as np

import sources
import spokes

RADII = (0.6, 0.8, 1.0, 1.2)
NAMES = ("20 and more", "15 to 20", "below 15", "bed")


def row(items: list[dict]) -> dict:
    out = {"pictures": len(items)}
    n = len(items) * len(RADII)
    cs = [c for item in items for c in item["crossings"] if any(abs(c["radius_mm"] - r) < 1e-6 for r in RADII)]
    out["stand_out"] = sum(c["stands_out"] for c in cs) / n
    out["spokes"] = sum(spokes.is_spoke(c) for c in cs) / n
    for name in NAMES:
        mine = [c for c in cs if sources.source(c) == name]
        out[f"stand_out {name}"] = sum(c["stands_out"] for c in mine) / n
        out[f"spokes {name}"] = sum(spokes.is_spoke(c) for c in mine) / n
        out[f"brightness {name}"] = float(np.median([c["brightness"] for c in mine])) if mine else float("nan")
        loc = np.array([c["length_over_chord"] for c in mine], dtype=float)
        out[f"straight {name}"] = float(np.mean(loc[np.isfinite(loc)] <= spokes.STRAIGHT)) if np.isfinite(loc).any() else float("nan")
        out[f"crossings {name}"] = len(mine) / n
    so = [c for c in cs if c["stands_out"]]
    loc = np.array([c["length_over_chord"] for c in so], dtype=float)
    out["stand_out straight"] = float(np.mean(loc[np.isfinite(loc)] <= spokes.STRAIGHT)) if np.isfinite(loc).any() else float("nan")
    out["stand_out length_over_chord"] = float(np.nanmedian(loc)) if np.isfinite(loc).any() else float("nan")
    out["stand_out under 26 um"] = sum(c["width_um"] < 26 for c in so) / n
    return out


def table(path: str, eyes: set, rules: list[str]) -> str:
    lines = ["| rule | pictures | stand out | on 20+ / 15 to 20 / below 15 / bed | of them under 26 um | straight | spokes | on 20+ / 15 to 20 / below 15 / bed | brightness 15 to 20 / below 15 | crossings found on 15 to 20 / below 15 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for rule in rules:
        items = sources.load(path, rule, eyes=eyes)
        if not items:
            continue
        r = row(items)
        lines.append(f"| {rule} | {r['pictures']} | {r['stand_out']:.1f} | " + " / ".join(f"{r['stand_out ' + n]:.1f}" for n in NAMES) + f" | {r['stand_out under 26 um']:.1f} | {r['stand_out straight']:.2f} | {r['spokes']:.1f} | " + " / ".join(f"{r['spokes ' + n]:.1f}" for n in NAMES) + f" | {r['brightness 15 to 20']:.2f} / {r['brightness below 15']:.2f} | {r['crossings 15 to 20']:.1f} / {r['crossings below 15']:.1f} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(table(sys.argv[1], {int(e) for e in sys.argv[2].split(",")}, sys.argv[3:]))
