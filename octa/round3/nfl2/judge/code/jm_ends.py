"""Where the capillaries of the nerve fibre bed end, and how near to the fovea the bed comes (second judge, third stage).

    python jm_ends.py PREFIX OUT.json

- An END is a point of the bed (label 0, not drawn) with one piece of the bed (whatever else stands there: a link, a tie).
  For every end in the field proper: the distance in the plane from the end to the wall of the nearest drawn piece
  (distance to its axis less its radius), over all drawn pieces and over the drawn pieces "in the layer" (the depth of
  the axis at the nearest point differs from the depth of the end by less than the radius + 6 um). Given: ends per mm2,
  the share of the ends nearer than 8 um to such a wall, between 3 and 6 um (a row of ends at one distance), and the
  same shares for all points of the bed (what a bed without a rule at walls would have at its ends), and the histogram
  in steps of 2 um.
- The distance from the foveal centre of the bed's nearest piece, and of the nearest 1 % and 5 % of its length.
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import jm_bed as B


def to_wall(px, py, pz, ax, ay, az, bx, by, bz, radius, room=0.006):
    """For points (px, py, pz): distance in the plane to the wall of the nearest drawn piece a-b (all; in the layer)."""
    out_all, out_layer = np.full(len(px), np.inf), np.full(len(px), np.inf)
    if len(ax) == 0 or len(px) == 0:
        return out_all, out_layer
    mid = np.column_stack([0.5 * (ax + bx), 0.5 * (ay + by)])
    half = 0.5 * np.hypot(bx - ax, by - ay)
    tree = cKDTree(mid)
    reach = 0.08 + float(radius.max()) + float(half.max())
    for start in range(0, len(px), 20000):
        sl = slice(start, start + 20000)
        found = cKDTree(np.column_stack([px[sl], py[sl]])).sparse_distance_matrix(tree, reach, output_type="ndarray")
        if len(found) == 0:
            continue
        i, j = found["i"] + start, found["j"]
        dx, dy = bx[j] - ax[j], by[j] - ay[j]
        t = np.clip(((px[i] - ax[j]) * dx + (py[i] - ay[j]) * dy) / np.maximum(dx * dx + dy * dy, 1e-18), 0.0, 1.0)
        d = np.hypot(px[i] - ax[j] - t * dx, py[i] - ay[j] - t * dy) - radius[j]
        zv = az[j] + t * (bz[j] - az[j])
        np.minimum.at(out_all, i, d)
        in_layer = np.abs(pz[i] - zv) < radius[j] + room
        np.minimum.at(out_layer, i[in_layer], d[in_layer])
    return out_all, out_layer


def main():
    prefix, out_path = sys.argv[1], Path(sys.argv[2])
    net = B.load(prefix)
    meta = net["meta"]
    (cx, cy), half = meta["field"]["centre"], float(meta["field"]["side"]) / 2
    drawn = net["role"] == 0
    bed = (net["bed"] == 0) & ~drawn
    s = np.flatnonzero(bed)
    d_ = np.flatnonzero(drawn)
    x, y, z = net["x"], net["y"], net["z"]
    out = {"prefix": prefix, "field": meta["field"]}
    if len(s) == 0:
        out_path.write_text(json.dumps(out) + "\n"); return
    deg = np.bincount(np.r_[net["a"][s], net["b"][s]], minlength=len(x))
    in_field = (np.abs(x - cx) <= half) & (np.abs(y - cy) <= half)
    ends = np.flatnonzero((deg == 1) & in_field)
    points = np.flatnonzero((deg >= 1) & in_field)
    args = (x[net["a"][d_]], y[net["a"][d_]], z[net["a"][d_]], x[net["b"][d_]], y[net["b"][d_]], z[net["b"][d_]], net["radius"][d_])
    e_all, e_layer = to_wall(x[ends], y[ends], z[ends], *args)
    p_all, p_layer = to_wall(x[points], y[points], z[points], *args)
    edges = np.arange(0.0, 0.0601, 0.002)

    def shares(d):
        n = max(len(d), 1)
        return {"nearer than 8 um": float((d < 0.008).sum() / n), "between 3 and 6 um": float(((d >= 0.003) & (d < 0.006)).sum() / n), "between 6 and 20 um": float(((d >= 0.006) & (d < 0.020)).sum() / n),
                "inside the lumen (below 0)": float((d < 0).sum() / n), "histogram in steps of 2 um from 0 to 60 um": [int(v) for v in np.histogram(d, edges)[0]]}

    area = 4 * half * half
    out["ends"] = {"number in the field proper": int(len(ends)), "per mm2": float(len(ends) / area), "to the wall of any drawn vessel": shares(e_all), "to the wall of a drawn vessel in the layer": shares(e_layer)}
    out["all points of the bed"] = {"number": int(len(points)), "to the wall of any drawn vessel": shares(p_all), "to the wall of a drawn vessel in the layer": shares(p_layer)}
    px, py, pl, _ = B.cut(net, bed)
    r = np.hypot(px, py)
    order = np.argsort(r)
    cum = np.cumsum(pl[order]) / pl.sum()
    out["distance from the foveal centre (mm)"] = {"nearest piece": float(r.min()), "nearest 1 % of the length": float(r[order][np.searchsorted(cum, 0.01)]), "nearest 5 %": float(r[order][np.searchsorted(cum, 0.05)]),
                                                   "length within 0.9 mm (mm)": float(pl[r < 0.9].sum()), "length within 0.8 mm (mm)": float(pl[r < 0.8].sum())}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1) + "\n")
    e, p = out["ends"], out["all points of the bed"]
    print(Path(prefix).name, "ends/mm2 %.1f" % e["per mm2"], "| ends 3-6 um from a wall in the layer %.3f (all points %.3f); nearer than 8 um %.3f (%.3f); any drawn 3-6 um %.3f (%.3f)" % (
        e["to the wall of a drawn vessel in the layer"]["between 3 and 6 um"], p["to the wall of a drawn vessel in the layer"]["between 3 and 6 um"], e["to the wall of a drawn vessel in the layer"]["nearer than 8 um"], p["to the wall of a drawn vessel in the layer"]["nearer than 8 um"],
        e["to the wall of any drawn vessel"]["between 3 and 6 um"], p["to the wall of any drawn vessel"]["between 3 and 6 um"]), "| nearest to the fovea %.3f mm" % out["distance from the foveal centre (mm)"]["nearest piece"])


if __name__ == "__main__":
    main()
