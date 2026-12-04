"""Rendered pictures: what the crossings on kept vessels, on pathway twigs and on the bed are like,
from the records of render_rules.py (one JSON line per picture)."""
from __future__ import annotations

import json
import sys

import numpy as np

import spokes


def load(path: str, rule: str | None = None, form: str = "loss", eyes: set | None = None) -> list[dict]:
    out = []
    for line in open(path).read().splitlines():
        item = json.loads(line)
        if (rule is None or item["rule"] == rule) and item["form"] == form and (eyes is None or item["eye"] in eyes):
            out.append(item)
    return out


def source(c: dict) -> str:
    """Where a crossing lies: on a drawn vessel of the superficial slab by its lumen class (in an eye of
    average calibre), otherwise on the bed. A piece that a rule sent down (bed label 2, 3 or 4) is not in the
    superficial slab: what is found over it is bed."""
    if c["on"] == "bed" or c.get("piece_bed", 1) != 1:
        return "bed"
    a = c["average_lumen_um"]
    return "below 15" if a < 15 else "15 to 20" if a < 20 else "20 and more"


def by_source(items: list[dict], radii=(0.6, 0.8, 1.0, 1.2)) -> dict:
    """Per source: crossings per picture and circle, share that stands out, share that is a spoke,
    brightness, width, length over chord, rms."""
    out = {}
    pictures = len(items)
    for name in ("20 and more", "15 to 20", "below 15", "bed"):
        cs = [c for item in items for c in item["crossings"] if source(c) == name and any(abs(c["radius_mm"] - r) < 1e-6 for r in radii)]
        if not cs:
            continue
        loc = np.array([c["length_over_chord"] for c in cs], dtype=float)
        rms = np.array([c["rms_um"] for c in cs], dtype=float)
        ok = np.isfinite(loc)
        out[name] = {
            "per_circle": len(cs) / pictures / len(radii), "stand_out": float(np.mean([c["stands_out"] for c in cs])), "spoke": float(np.mean([spokes.is_spoke(c) for c in cs])),
            "brightness": float(np.median([c["brightness"] for c in cs])), "width_um": float(np.median([c["width_um"] for c in cs])), "excess": float(np.nanmedian([c["excess"] for c in cs])),
            "followed": float(ok.mean()), "length_over_chord": float(np.median(loc[ok])) if ok.any() else float("nan"), "straight": float(np.mean(loc[ok] <= spokes.STRAIGHT)) if ok.any() else float("nan"),
            "rms_um": float(np.median(rms[ok])) if ok.any() else float("nan"), "within_20": float(np.mean([c["angle_deg"] <= 20 for c in cs if np.isfinite(c["angle_deg"])])),
        }  # fmt: skip
    return out


if __name__ == "__main__":
    for path in sys.argv[2:]:
        items = load(path, sys.argv[1])
        print(path.split("/")[-1], sys.argv[1], len(items), "pictures")
        for name, v in by_source(items).items():
            print(f"  {name:12s} " + " ".join(f"{k} {x:.2f}" if k not in ("length_over_chord",) else f"{k} {x:.3f}" for k, x in v.items()))
