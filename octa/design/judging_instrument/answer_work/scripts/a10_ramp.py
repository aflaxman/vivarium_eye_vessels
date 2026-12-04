"""A10: how exact is the ramp of the occupancy (3.2), and does a cap at the width of the lumen mend it?

Two things were wrong with the attacker's X15 (a), which version 2 of the text first copied:
  - at angle 0 it moved the vessel along itself, so the axis of a vessel that runs along the grid never lay on
    the centres of a row of fine pixels (the worst place for a thin lumen);
  - it summed over a square window and took the length of the line inside it; at 45 degrees the strip is cut
    by the corners of the window, a loss of r / 283 of the area that is the window's and not the rule's.
Here the vessel is moved across itself (16 places within a fine pixel), at angles from 0 to 45 degrees, and
the sum is taken over whole columns 100 to 300, where the true area of the strip is exactly 200 x 2 r / cos.

  rule "run":  cov = clip(r - d + 0.5, 0, 1)                (E3 chain, every run up to A9)
  rule "cap":  cov = clip(r - d + 0.5, 0, min(1, 2 r))      (the exact share of a strip of width 2 r along an axis)

    python a10_ramp.py  ->  out/a10_ramp.json
"""
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out"
n = 400
yy, xx = np.indices((n, n)) + 0.5


def ratios(r, rule, angles, places=16):
    top = 1.0 if rule == "run" else min(1.0, 2.0 * r)
    out = {}
    for angle in angles:
        th = np.radians(angle)
        vals = []
        for off in np.linspace(0, 1, places, endpoint=False):
            d = np.abs((xx - 200.0) * np.sin(th) - (yy - 200.0) * np.cos(th) - off)
            cov = np.clip(r - d + 0.5, 0.0, top)
            vals.append(float(cov[:, 100:300].sum() / (200.0 * 2.0 * r / np.cos(th))))
        out[float(angle)] = vals
    return out


result = {"radii": {}}
for r in (0.2, 0.3, 0.45, 0.5, 0.7, 0.8, 1.0, 1.5, 2.0, 4.0, 8.0):
    row = {}
    for rule in ("run", "cap"):
        by = ratios(r, rule, (0.0, 15.0, 30.0, 45.0))
        allv = [v for vals in by.values() for v in vals]
        row[rule] = {"least": min(allv), "greatest": max(allv), "mean": float(np.mean(allv)), "axis_least": min(by[0.0]), "axis_greatest": max(by[0.0])}
    result["radii"][str(r)] = row
    a, c = row["run"], row["cap"]
    print(f"r = {r:4.2f} fine px | as run: {a['least']:.3f} to {a['greatest']:.3f}, mean {a['mean']:.3f} (along an axis {a['axis_least']:.3f} to {a['axis_greatest']:.3f})"
          f" | capped: {c['least']:.3f} to {c['greatest']:.3f}, mean {c['mean']:.3f} (along an axis {c['axis_least']:.3f} to {c['axis_greatest']:.3f})")

# the capped rule by band of radius, angles every 5 degrees: the tolerance of T-R1
bands = {"0.2 to 0.3": (0.2, 0.3), "0.3 to 0.5": (0.3, 0.5), "0.5 to 1": (0.5, 1.0), "1 to 2": (1.0, 2.0), "2 to 4": (2.0, 4.0), "4 to 12": (4.0, 12.0)}
result["bands_capped"] = {}
for name, (lo_r, hi_r) in bands.items():
    least, greatest, means = 1.0, 1.0, []
    for r in np.linspace(lo_r, hi_r, 11):
        by = ratios(float(r), "cap", np.arange(0.0, 46.0, 5.0))
        for vals in by.values():
            least, greatest = min(least, min(vals)), max(greatest, max(vals))
            means.append(float(np.mean(vals)))
    result["bands_capped"][name] = {"least": least, "greatest": greatest, "least_mean_over_places": min(means), "greatest_mean_over_places": max(means)}
    print(f"capped rule, radius {name} fine px: {least:.3f} to {greatest:.3f}; mean over the places of one angle {min(means):.3f} to {max(means):.3f}")
(OUT / "a10_ramp.json").write_text(json.dumps(result, indent=1) + "\n")
