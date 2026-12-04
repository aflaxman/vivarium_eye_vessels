"""Round 3, judge A: the loops of the intermediate bed plane by plane (new; the round 2 raster is used as it is).

    python r3planes.py DESIGN NAME PREFIX OUT.json        (a field that holds the window of 1 x 1 mm at (2, 0))

Round 2's "share of the window inside enclosed loops" rasterises the projection of a bed's own vessels. For a
bed in two planes that projection closes loops with vessels that pass over each other without joining. Here
the capillaries of the intermediate bed are split by depth into the part above and the part below the local
middle of the bed (the length-weighted mean depth of its capillaries within 150 um; pieces steeper than 30
degrees, the capillaries that join the planes, belong to neither), and the same raster (`r2fields.loops`,
between centrelines and wall to wall, padded) is run on each part and on both together. For a flat bed the
split is arbitrary (it cuts one sheet in two), so the number means something only where the depths have two
modes; the share of the length within 3 um of the local middle says whether they have.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import netlib as nl
import r2fields as rf

NASAL = (2.0, 0.0)


def main() -> None:
    design, name, prefix, out_path = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
    net = nl.load(design, name, prefix)
    window = (NASAL[0] - 0.5, NASAL[1] - 0.5, NASAL[0] + 0.5, NASAL[1] + 0.5)
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    near = (mx > window[0] - rf.PAD - 0.2) & (mx < window[2] + rf.PAD + 0.2) & (my > window[1] - rf.PAD - 0.2) & (my < window[3] + rf.PAD + 0.2)
    bed = near & ~net.tree & (net.bed == 2)
    idx = np.flatnonzero(bed)
    z = ((net.depth[net.a] + net.depth[net.b]) / 2)[idx]
    w = net.length3[idx]
    pts = np.column_stack([mx[idx], my[idx]])
    tree = cKDTree(pts)
    local = np.array([np.average(z[n_], weights=w[n_]) for n_ in tree.query_ball_point(pts, 0.15)])
    dev = 1000 * (z - local)
    incl = np.degrees(np.arctan2(np.abs(net.depth[net.a] - net.depth[net.b])[idx], np.maximum(net.length2[idx], 1e-9)))
    steep = incl > 30.0
    upper = np.zeros(net.n_segments, bool)
    lower = np.zeros(net.n_segments, bool)
    upper[idx[(dev < 0) & ~steep]] = True
    lower[idx[(dev >= 0) & ~steep]] = True
    inside = (mx[idx] >= window[0]) & (mx[idx] <= window[2]) & (my[idx] >= window[1]) & (my[idx] <= window[3])
    area = 1.0
    out: dict = {
        "design": design, "name": name,
        "length_mm_per_mm2 (en face, in the window)": {"all of the bed": float(net.length2[idx][inside].sum() / area), "above the local middle": float(net.length2[idx][inside & (dev < 0) & ~steep].sum() / area),
                                                    "below": float(net.length2[idx][inside & (dev >= 0) & ~steep].sum() / area), "steeper than 30 degrees (between the planes)": float(net.length2[idx][inside & steep].sum() / area)},
        "share_of_length_within_3um_of_the_local_middle": float(w[inside & (np.abs(dev) < 3)].sum() / max(w[inside].sum(), 1e-12)),
        "depth_about_the_local_middle_um (5, 25, 50, 75, 95 % of length)": [float(v) for v in np.quantile(dev[inside], [0.05, 0.25, 0.5, 0.75, 0.95])] if inside.any() else None,
    }
    for label, mask in (("both together (round 2's number)", bed), ("above the local middle alone", upper), ("below alone", lower)):
        between = rf.loops(net, mask, window, False)
        wall = rf.loops(net, mask, window, True)
        out[label] = {"share_of_window_in_closed_loops (between centrelines)": between.get("share_of_window_in_closed_loops"), "loops": between.get("loops"), "mean_um2 (wall to wall)": wall.get("mean_um2"), "share_of_window_in_closed_loops (wall to wall)": wall.get("share_of_window_in_closed_loops")}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1) + "\n")
    print(name, json.dumps({k: (round(v["share_of_window_in_closed_loops (between centrelines)"], 3) if v.get("share_of_window_in_closed_loops (between centrelines)") is not None else None) for k, v in out.items() if isinstance(v, dict) and "loops" in v}), "| lengths", {k: round(v, 1) for k, v in out["length_mm_per_mm2 (en face, in the window)"].items()}, "| within 3 um of the middle", round(out["share_of_length_within_3um_of_the_local_middle"], 3))


if __name__ == "__main__":
    main()
