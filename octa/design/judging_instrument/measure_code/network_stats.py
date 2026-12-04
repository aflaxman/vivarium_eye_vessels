"""What the networks hold inside the field: length per area by bed, capillary lumens, speeds.

    python -I network_stats.py OUT.json

Length per area counts the projected (x, y) length of the segments whose middle lies in the field,
because that is what an en face picture can show. Lumens and speeds are weighted by that length.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_lib as rl


def weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float) -> float:
    order = np.argsort(values)
    c = np.cumsum(weights[order])
    return float(values[order][np.searchsorted(c, q * c[-1])])


def stats(name: str) -> dict:
    nodes, segments, meta = rl.load_raw(name)
    side = meta["field"]["side"]
    cx, cy = meta["field"]["centre"]
    xa, ya = nodes["x"].reindex(segments["a"]).to_numpy(float), nodes["y"].reindex(segments["a"]).to_numpy(float)
    xb, yb = nodes["x"].reindex(segments["b"]).to_numpy(float), nodes["y"].reindex(segments["b"]).to_numpy(float)
    length = np.hypot(xa - xb, ya - yb)
    inside = (np.abs((xa + xb) / 2 - cx) <= side / 2) & (np.abs((ya + yb) / 2 - cy) <= side / 2) & np.isfinite(length)
    kind, bed = segments["kind"].to_numpy(int), segments["bed"].to_numpy(int)
    lumen = 2000.0 * segments["radius"].to_numpy(float)
    speed = segments["speed"].to_numpy(float) if "speed" in segments else np.full(len(segments), np.nan)
    area = side * side
    out = {"field_mm": side, "segments_in_field": int(inside.sum()), "length_mm_per_mm2": {}, "capillary_lumen_um": {}, "capillary_speed_mm_s": {}}
    for label, pick in (("capillaries, bed 0 (nerve fibre layer)", (kind == 3) & (bed == 0)), ("capillaries, bed 1 (superficial)", (kind == 3) & (bed == 1)), ("capillaries, bed 2 (intermediate)", (kind == 3) & (bed == 2)),
                        ("capillaries, bed 3 (deep)", (kind == 3) & (bed == 3)), ("capillaries, connecting", (kind == 3) & (bed == 4)), ("arteries and veins, beds 0 and 1", (kind != 3) & (bed <= 1)),
                        ("arteries and veins, beds 2 and 3", (kind != 3) & ((bed == 2) | (bed == 3))), ("all vessels, beds 0 and 1", bed <= 1), ("all vessels, beds 2 and 3", (bed == 2) | (bed == 3)), ("all vessels", np.ones(len(bed), bool))):  # fmt: skip
        out["length_mm_per_mm2"][label] = float(length[inside & pick].sum() / area)
    for label, pick in (("all beds", kind == 3), ("beds 0 and 1", (kind == 3) & (bed <= 1)), ("beds 2 and 3", (kind == 3) & ((bed == 2) | (bed == 3)))):
        chosen = inside & pick & (length > 0)
        if chosen.sum() < 10:
            continue
        w = length[chosen]
        out["capillary_lumen_um"][label] = {"median": weighted_quantile(lumen[chosen], w, 0.5), "p05": weighted_quantile(lumen[chosen], w, 0.05), "p95": weighted_quantile(lumen[chosen], w, 0.95), "mean": float(np.average(lumen[chosen], weights=w))}
        v = speed[chosen]
        if np.isfinite(v).any():
            ok = np.isfinite(v)
            out["capillary_speed_mm_s"][label] = {
                "median": weighted_quantile(v[ok], w[ok], 0.5), "p10": weighted_quantile(v[ok], w[ok], 0.10), "p25": weighted_quantile(v[ok], w[ok], 0.25), "p75": weighted_quantile(v[ok], w[ok], 0.75),
                "share_of_length_at_zero": float(w[ok][v[ok] == 0].sum() / w[ok].sum()), "share_of_length_without_speed": float(w[~ok].sum() / w.sum()),
                "share_of_length_below_0p05": float(w[ok][v[ok] < 0.05].sum() / w[ok].sum()),
            }  # fmt: skip
        else:
            out["capillary_speed_mm_s"][label] = "no speeds"
    return out


if __name__ == "__main__":
    result = {name: stats(name) for name in rl.NETWORKS}
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n")
    for name, r in result.items():
        l = r["length_mm_per_mm2"]
        lum = r["capillary_lumen_um"].get("all beds", {})
        sp = r["capillary_speed_mm_s"].get("all beds")
        print(f"{name:16s} cap length mm/mm2 bed0 {l['capillaries, bed 0 (nerve fibre layer)']:5.1f} bed1 {l['capillaries, bed 1 (superficial)']:5.1f} bed2 {l['capillaries, bed 2 (intermediate)']:5.1f} bed3 {l['capillaries, bed 3 (deep)']:5.1f}; A+V beds 0-1 {l['arteries and veins, beds 0 and 1']:5.1f}, beds 2-3 {l['arteries and veins, beds 2 and 3']:5.1f}; lumen median {lum.get('median', float('nan')):.2f} ({lum.get('p05', float('nan')):.1f} to {lum.get('p95', float('nan')):.1f}); speed {sp if isinstance(sp, str) else round(sp['median'], 3)}")
