"""Measurement 9. Do two networks of one eye agree where their fields overlap: the 3 mm and the
6 mm field at the fovea of seed 2001, compared inside the 3 mm field.

A segment of one network has a counterpart in the other if a segment there has both ends within
a tolerance of its ends (the two ends in either order; x, y and depth). The tolerance is 1 nm
(the same vessel piece) and, to see what a difference is, 1 um.
"""

from __future__ import annotations

import json
import sys

import numpy as np
from scipy.spatial import cKDTree

import netlib as nl
from paths import DESIGNS, WORK

FIELD = 1.5


def segments_in_field(net: nl.Net, pad: float = 0.0) -> np.ndarray:
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    return np.flatnonzero((np.abs(mx) <= FIELD + pad) & (np.abs(my) <= FIELD + pad))


def ends(net: nl.Net, idx: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    pa = np.column_stack([net.x[net.a[idx]], net.y[net.a[idx]], net.depth[net.a[idx]]])
    pb = np.column_stack([net.x[net.b[idx]], net.y[net.b[idx]], net.depth[net.b[idx]]])
    return pa, pb


def match(net_a: nl.Net, net_b: nl.Net, tol: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For the segments of net_a in the field: index of the counterpart in net_b (-1 if none) and
    whether it runs the same way."""
    ia = segments_in_field(net_a)
    ib = segments_in_field(net_b, pad=0.05)
    pa0, pa1 = ends(net_a, ia)
    pb0, pb1 = ends(net_b, ib)
    key_b = np.hstack([pb0, pb1])
    key_b_rev = np.hstack([pb1, pb0])
    tree = cKDTree(np.vstack([key_b, key_b_rev]))
    dist, j = tree.query(np.hstack([pa0, pa1]), distance_upper_bound=tol * 1.5)
    found = np.isfinite(dist) & (dist <= tol * 1.5)
    counterpart = np.where(found, ib[np.minimum(j, 2 * len(ib) - 1) % len(ib)], -1)
    same_way = np.where(found, j < len(ib), True)
    return ia, counterpart, same_way


def compare(net_small: nl.Net, net_large: nl.Net) -> dict:
    out: dict = {}
    for tol, label in ((1e-6, "1nm"), (1e-3, "1um")):
        ia, cp, same_way = match(net_small, net_large, tol)
        length = net_small.length3[ia]
        found = cp >= 0
        row: dict = {
            "segments_in_field": int(len(ia)),
            "with_a_counterpart": int(found.sum()),
            "share_of_length_with_a_counterpart": float(length[found].sum() / length.sum()),
            "share_of_length_without_by_bed": {nl.BEDS[b]: float(length[~found & (net_small.bed[ia] == b)].sum() / max(length[net_small.bed[ia] == b].sum(), 1e-12)) for b in range(5)},
            "share_of_drawn_length_without": float(length[~found & net_small.tree[ia]].sum() / max(length[net_small.tree[ia]].sum(), 1e-12)),
        }
        ja, cpb, _ = match(net_large, net_small, tol)
        lb = net_large.length3[ja]
        row["other_way: share_of_length_of_the_6mm_network_in_the_field_with_a_counterpart"] = float(lb[cpb >= 0].sum() / lb.sum())
        row["other_way: segments_without"] = int((cpb < 0).sum())
        s, l = ia[found], cp[found]
        w = length[found]
        r_rel = np.abs(net_small.radius[s] - net_large.radius[l]) / net_small.radius[s]
        row["of_those_with_a_counterpart"] = {
            "share_with_the_same_lumen (to 1e-9)": float(w[r_rel < 1e-9].sum() / w.sum()),
            "share_with_a_lumen_within_1_percent": float(w[r_rel < 0.01].sum() / w.sum()),
            "share_with_a_lumen_more_than_10_percent_off": float(w[r_rel > 0.10].sum() / w.sum()),
            "share_with_the_same_kind": float(w[net_small.kind[s] == net_large.kind[l]].sum() / w.sum()),
            "share_with_the_same_bed": float(w[net_small.bed[s] == net_large.bed[l]].sum() / w.sum()),
            "share_with_the_same_role": float(w[net_small.role[s] == net_large.role[l]].sum() / w.sum()),
        }
        # flow of the vessels that are not drawn
        sign = np.where(same_way[found], 1.0, -1.0)
        fs, fl = net_small.flow[s], sign * net_large.flow[l]
        ok = np.isfinite(fs) & np.isfinite(fl) & ~net_small.tree[s]
        scale = np.maximum(np.abs(fs[ok]), np.abs(fl[ok]))
        rel = np.where(scale > 0, np.abs(fs[ok] - fl[ok]) / np.maximum(scale, 1e-300), 0.0)
        wf = w[ok]
        mx, my = (net_small.x[net_small.a[s]] + net_small.x[net_small.b[s]]) / 2, (net_small.y[net_small.a[s]] + net_small.y[net_small.b[s]]) / 2
        core = (np.abs(mx[ok]) < 1.0) & (np.abs(my[ok]) < 1.0)

        def flow_block(sel: np.ndarray) -> dict:
            if not sel.any():
                return {}
            return {
                "relative_difference_median": float(nl.weighted_quantile(rel[sel], wf[sel], 0.5)[0]),
                "p90": float(nl.weighted_quantile(rel[sel], wf[sel], 0.9)[0]),
                "share_of_length_more_than_1_percent_off": float(wf[sel][rel[sel] > 0.01].sum() / wf[sel].sum()),
                "share_more_than_10_percent_off": float(wf[sel][rel[sel] > 0.10].sum() / wf[sel].sum()),
                "share_more_than_30_percent_off": float(wf[sel][rel[sel] > 0.30].sum() / wf[sel].sum()),
                "share_running_the_other_way": float(wf[sel][np.sign(fs[ok][sel]) * np.sign(fl[ok][sel]) < 0].sum() / wf[sel].sum()),
            }

        row["flow_of_vessels_not_drawn"] = {"whole_3mm_field": flow_block(np.ones(len(rel), bool)), "more_than_0.5mm_inside_its_edge": flow_block(core), "within_0.5mm_of_its_edge": flow_block(~core)}
        out[f"ends_within_{label}"] = row
    return out


def main() -> None:
    path = WORK / "m9.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        small, large = nl.load(design, "fovea3_2001"), nl.load(design, "fovea6_2001")
        result[design] = compare(small, large)
        for key, row in result[design].items():
            print(design, key, json.dumps(nl.rounded(row))[:1800])
    path.write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
