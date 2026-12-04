"""Is a place of the eye the same in every field that holds it?

    python same_place.py SMALL_PREFIX LARGE_PREFIX [OUT.json]

Every piece of the smaller field whose two ends lie in the field proper (not in its margin) is looked
for in the larger field: a piece there whose two ends lie within ``TOLERANCE`` of its ends (either
way round). Reported: pieces of the smaller field, pieces without the same piece in the larger, pieces
with another lumen, bed, kind or role, by bed; the same the other way round for the pieces of the
larger field that lie in the smaller field proper; and for the pieces without a partner how far they
lie from the edge of the smaller field proper (a difference at the edge alone is a matter of the
margin, one in the middle is a fault of the rules).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

TOLERANCE = 1e-6  # mm: a nanometre


def pieces(prefix: str) -> tuple[pd.DataFrame, dict]:
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    x, y, z = nodes["x"], nodes["y"], nodes["depth"]
    out = pd.DataFrame({
        "xa": x.reindex(seg["a"]).to_numpy(), "ya": y.reindex(seg["a"]).to_numpy(), "za": z.reindex(seg["a"]).to_numpy(),
        "xb": x.reindex(seg["b"]).to_numpy(), "yb": y.reindex(seg["b"]).to_numpy(), "zb": z.reindex(seg["b"]).to_numpy(),
        "radius": seg["radius"].to_numpy(), "kind": seg["kind"].to_numpy(), "bed": seg["bed"].to_numpy(), "role": seg["role"].to_numpy(),
    })
    return out, meta


def keys(p: pd.DataFrame) -> np.ndarray:
    """The two ends of each piece in a fixed order (the lower end first), as one point of six numbers."""
    a = p[["xa", "ya", "za"]].to_numpy()
    b = p[["xb", "yb", "zb"]].to_numpy()
    swap = (a[:, 0] > b[:, 0]) | ((a[:, 0] == b[:, 0]) & (a[:, 1] > b[:, 1]))
    return np.where(swap[:, None], np.hstack([b, a]), np.hstack([a, b]))


def one_way(small: pd.DataFrame, large: pd.DataFrame, box: tuple[float, float, float, float]) -> dict:
    x0, y0, x1, y1 = box
    inside = (small[["xa", "xb"]].min(axis=1) >= x0) & (small[["xa", "xb"]].max(axis=1) <= x1) & (small[["ya", "yb"]].min(axis=1) >= y0) & (small[["ya", "yb"]].max(axis=1) <= y1)
    s = small[inside.to_numpy()].reset_index(drop=True)
    ks, kl = keys(s), keys(large)
    dist, index = cKDTree(kl).query(ks, distance_upper_bound=1e-3)
    found = dist <= TOLERANCE
    near = np.isfinite(dist)
    partner = large.iloc[np.minimum(index, len(large) - 1)].reset_index(drop=True)
    other_lumen = found & (np.abs(partner["radius"].to_numpy() - s["radius"].to_numpy()) > 1e-9)
    other_label = found & ((partner["kind"].to_numpy() != s["kind"].to_numpy()) | (partner["bed"].to_numpy() != s["bed"].to_numpy()) | (partner["role"].to_numpy() != s["role"].to_numpy()))
    mid_x, mid_y = 0.5 * (s["xa"] + s["xb"]).to_numpy(), 0.5 * (s["ya"] + s["yb"]).to_numpy()
    to_edge = np.minimum.reduce([mid_x - x0, x1 - mid_x, mid_y - y0, y1 - mid_y])
    lost = ~found
    out = {
        "pieces": int(len(s)),
        "without_the_same_piece": int(lost.sum()),
        "of_these_within_1um_of_a_piece": int((lost & near).sum()),
        "with_another_lumen": int(other_lumen.sum()),
        "with_another_kind_bed_or_role": int(other_label.sum()),
        "largest_distance_of_matched_ends_mm": float(dist[found].max()) if found.any() else None,
        "by_bed": {str(b): {"pieces": int((s["bed"] == b).sum()), "without": int((lost & (s["bed"] == b).to_numpy()).sum())} for b in sorted(s["bed"].unique())},
        "drawn_vessels": {"pieces": int((s["role"] == 0).sum()), "without": int((lost & (s["role"] == 0).to_numpy()).sum())},
    }
    if lost.any():
        q = np.quantile(1e3 * to_edge[lost], [0.0, 0.5, 0.9, 1.0])
        out["pieces_without_partner_um_from_the_edge_of_the_field (least, median, 90 %, most)"] = [float(v) for v in q]
        out["pieces_without_partner_further_than_100um_from_the_edge"] = int((lost & (to_edge > 0.1)).sum())
        out["pieces_without_partner_further_than_300um_from_the_edge"] = int((lost & (to_edge > 0.3)).sum())
        where = np.column_stack([mid_x[lost], mid_y[lost]])
        out["examples_xy_mm"] = where[np.argsort(-to_edge[lost])[:8]].round(4).tolist()
    return out


def compare(small_prefix: str, large_prefix: str) -> dict:
    small, meta_s = pieces(small_prefix)
    large, meta_l = pieces(large_prefix)
    (cx, cy), side = meta_s["field"]["centre"], meta_s["field"]["side"]
    box = (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
    return {
        "small": {"prefix": small_prefix, "field": meta_s["field"]},
        "large": {"prefix": large_prefix, "field": meta_l["field"]},
        "tolerance_mm": TOLERANCE,
        "small_in_large": one_way(small, large, box),
        "large_in_small": one_way(large, small, box),
    }


if __name__ == "__main__":
    result = compare(sys.argv[1], sys.argv[2])
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(json.dumps(result, indent=1) + "\n")
    for way in ("small_in_large", "large_in_small"):
        print(way, json.dumps(result[way]))
