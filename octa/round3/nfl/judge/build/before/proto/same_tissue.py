"""Is a small field, piece for piece, the part of a larger field of the same eye?

    python same_tissue.py SMALL_PREFIX LARGE_PREFIX [inset_mm]

Pieces are matched by the places of their two ends to 1 nm (x, y and depth), whatever their
order. Reports, by bed, the pieces of the small field (inside its field and margin less
``inset``) that have no partner in the large one, and among the partners those with another
lumen, kind or role."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def keys(nodes: pd.DataFrame, seg: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    q = 1e6  # 1 nm in mm
    x, y, z = (np.round(nodes[c].to_numpy() * q).astype(np.int64) for c in ("x", "y", "depth"))
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    ka = np.stack([x[a], y[a], z[a]], axis=1)
    kb = np.stack([x[b], y[b], z[b]], axis=1)
    swap = (ka[:, 0] > kb[:, 0]) | ((ka[:, 0] == kb[:, 0]) & (ka[:, 1] > kb[:, 1])) | ((ka[:, 0] == kb[:, 0]) & (ka[:, 1] == kb[:, 1]) & (ka[:, 2] > kb[:, 2]))
    lo, hi = np.where(swap[:, None], kb, ka), np.where(swap[:, None], ka, kb)
    key = np.concatenate([lo, hi], axis=1)
    mid_x = 0.5 * (nodes["x"].to_numpy()[a] + nodes["x"].to_numpy()[b])
    mid_y = 0.5 * (nodes["y"].to_numpy()[a] + nodes["y"].to_numpy()[b])
    return key, mid_x, mid_y


def compare(small: str, large: str, inset: float = 0.0) -> dict:
    ns, ss = pd.read_parquet(f"{small}_nodes.parquet"), pd.read_parquet(f"{small}_segments.parquet")
    nl, sl = pd.read_parquet(f"{large}_nodes.parquet"), pd.read_parquet(f"{large}_segments.parquet")
    meta = json.loads(Path(f"{small}.json").read_text())
    cx, cy = meta["field"]["centre"]
    half = meta["field"]["side"] / 2 + meta["field"]["margin"] - inset
    ks, mx, my = keys(ns, ss)
    kl, _, _ = keys(nl, sl)
    inside = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    table_l = pd.DataFrame(kl).assign(row=np.arange(len(kl))).drop_duplicates(subset=list(range(6)))
    table_s = pd.DataFrame(ks).assign(row_s=np.arange(len(ks)))
    joined = table_s.merge(table_l, on=list(range(6)), how="left")
    partner = joined["row"].to_numpy()
    found = ~np.isnan(partner)
    out = {"pieces_compared": int(inside.sum()), "without_partner": int((inside & ~found).sum()), "by_bed": {}}
    rows_s = np.flatnonzero(inside & found)
    rows_l = partner[rows_s].astype(np.int64)
    for column in ("radius", "kind", "bed", "role"):
        a_, b_ = ss[column].to_numpy()[rows_s], sl[column].to_numpy()[rows_l]
        out[f"other_{column}"] = int((np.abs(a_.astype(float) - b_.astype(float)) > 1e-12).sum())
    bed, role = ss["bed"].to_numpy(), ss["role"].to_numpy()
    for b in sorted(set(bed.tolist())):
        sel = inside & (bed == b)
        out["by_bed"][int(b)] = {"pieces": int(sel.sum()), "without_partner": int((sel & ~found).sum())}
    sel = inside & (role == 0)
    out["drawn_vessels"] = {"pieces": int(sel.sum()), "without_partner": int((sel & ~found).sum())}
    lost = inside & ~found
    if lost.any():  # how far inside the saved field the differences reach
        edge = half + inset - np.maximum(np.abs(mx[lost] - cx), np.abs(my[lost] - cy))
        out["deepest_difference_mm_inside_the_saved_edge"] = float(edge.max())
        out["differences_by_distance_inside_mm"] = {f"{lo:.1f}-{lo + 0.2:.1f}": int(((edge >= lo) & (edge < lo + 0.2)).sum()) for lo in np.arange(0, 2.0, 0.2) if ((edge >= lo) & (edge < lo + 0.2)).any()}
    # the other way round: pieces of the large field in that region that the small one lacks
    kl2, lx, ly = keys(nl, sl)
    inside_l = (np.abs(lx - cx) <= half) & (np.abs(ly - cy) <= half)
    table_s2 = pd.DataFrame(ks).drop_duplicates().assign(hit=1)
    joined2 = pd.DataFrame(kl2).merge(table_s2, on=list(range(6)), how="left")
    out["large_field_pieces_there"] = int(inside_l.sum())
    out["large_field_pieces_missing_in_small"] = int((inside_l & joined2["hit"].isna().to_numpy()).sum())
    return out


if __name__ == "__main__":
    print(json.dumps(compare(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.0), indent=1))
