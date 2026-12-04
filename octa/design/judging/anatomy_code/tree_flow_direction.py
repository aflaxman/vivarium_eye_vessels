"""Do the flows that a network gives to its drawn vessels run the right way: in an artery from the
parent to the child of the node table (away from the disc), in a vein from the child to the parent.

Each drawn segment is matched to the row of the node table whose two ends are its ends (to 1 um,
either order); a design that cut the drawn vessels into shorter pieces is matched by the nearest
row and the direction of the piece along that row. Writes anatomy_work/tree_flow.json."""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import netlib as nl
from paths import DESIGNS, WORK


def table(seed: int) -> pd.DataFrame:
    return pd.read_parquet(WORK / "eyes" / f"eye{seed}_nodes.parquet")


def check(net: nl.Net, eye: pd.DataFrame) -> dict:
    child = eye[eye["parent"] >= 0]
    px, py = eye["x"].reindex(child["parent"]).to_numpy(), eye["y"].reindex(child["parent"]).to_numpy()
    cx, cy = child["x"].to_numpy(), child["y"].to_numpy()
    mid = cKDTree(np.column_stack([(px + cx) / 2, (py + cy) / 2]))
    idx = np.flatnonzero(net.tree & np.isfinite(net.flow) & (net.flow != 0))
    half = net.side / 2
    c0, c1 = net.centre
    mx, my = (net.x[net.a[idx]] + net.x[net.b[idx]]) / 2, (net.y[net.a[idx]] + net.y[net.b[idx]]) / 2
    keep = (np.abs(mx - c0) <= half) & (np.abs(my - c1) <= half)
    idx, mx, my = idx[keep], mx[keep], my[keep]
    # nearest rows of the node table by the middle; among 6 candidates take the one whose axis the piece lies on
    dist, cand = mid.query(np.column_stack([mx, my]), k=6)
    ax, ay = net.x[net.b[idx]] - net.x[net.a[idx]], net.y[net.b[idx]] - net.y[net.a[idx]]
    best = np.full(len(idx), -1)
    best_off = np.full(len(idx), np.inf)
    for k in range(cand.shape[1]):
        r = cand[:, k]
        dx, dy = cx[r] - px[r], cy[r] - py[r]
        ll = np.maximum(dx * dx + dy * dy, 1e-18)
        t = ((mx - px[r]) * dx + (my - py[r]) * dy) / ll
        off = np.hypot(mx - px[r] - np.clip(t, 0, 1) * dx, my - py[r] - np.clip(t, 0, 1) * dy)
        better = off < best_off
        best[better], best_off[better] = r[better], off[better]
    r = best
    along = ax * (cx[r] - px[r]) + ay * (cy[r] - py[r])  # > 0: a is on the parent side
    matched = (best_off < 0.001) & (along != 0)
    kind = net.kind[idx]
    downstream = np.sign(net.flow[idx]) * np.sign(along)  # +1: blood runs from parent to child
    right = np.where(kind == 1, downstream > 0, downstream < 0)
    length = net.length2[idx]
    out = {"drawn_segments_with_a_flow_in_field": int(len(idx)), "matched_to_a_row_of_the_node_table": int(matched.sum())}
    for k, name in ((1, "arteries"), (2, "veins")):
        sel = matched & (kind == k)
        out[name] = {
            "length_mm": float(length[sel].sum()),
            "share_of_length_with_blood_running_the_right_way": float(length[sel & right].sum() / max(length[sel].sum(), 1e-12)),
        }
    # is the flow of a drawn vessel the flow of the node table (in the design's own units: only the ratio matters)
    eye_flow = child["flow"].to_numpy()[r]
    ratio = np.abs(net.flow[idx][matched]) / np.maximum(eye_flow[matched], 1e-30)
    out["flow_over_node_table_flow"] = {"median_mm3_s_per_mm2": float(np.median(ratio)), "p5": float(np.quantile(ratio, 0.05)), "p95": float(np.quantile(ratio, 0.95)), "share_within_1_percent_of_the_median": float((np.abs(ratio / np.median(ratio) - 1) < 0.01).mean())}
    speed = np.abs(net.flow[idx]) / (np.pi * net.radius[idx] ** 2)
    for k, name in ((1, "arteries"), (2, "veins")):
        for lo, hi in ((10, 20), (20, 40), (40, 400)):
            sel = (kind == k) & (net.diameter_um[idx] >= lo) & (net.diameter_um[idx] < hi)
            if sel.sum() > 5:
                out[f"speed_mm_s_in_drawn_{name}_{lo}-{hi}um"] = {"median": float(np.median(speed[sel])), "p5": float(np.quantile(speed[sel], 0.05)), "p95": float(np.quantile(speed[sel], 0.95))}
    return out


def main() -> None:
    result: dict = {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result[design] = {}
        for name, seed in (("fovea3_2001", 2001), ("fovea3_57", 57)):
            result[design][name] = check(nl.load(design, name), table(seed))
            print(design, name, json.dumps(nl.rounded(result[design][name])))
    (WORK / "tree_flow.json").write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
