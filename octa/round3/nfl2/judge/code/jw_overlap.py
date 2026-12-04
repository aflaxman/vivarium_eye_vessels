"""Two fields of one eye that overlap in part (two tiles): are the pieces whose middle lies in what BOTH save the same?

    python jw_overlap.py PREFIX_A PREFIX_B OUT.json

A piece is its two ends (x, y, depth) rounded to 1 nm in a fixed order, with lumen (to 1e-9 mm), kind, bed and role. The
region is the intersection of the two saved boxes (field and margin of each). Reported both ways, by bed. (same_tissue.py
of judge B asks for one field inside the other; this is for tiles.)"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

BEDS = {0: "nerve fibre bed", 1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}

def pieces(prefix):
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); seg = pd.read_parquet(f"{prefix}_segments.parquet"); meta = json.loads(Path(f"{prefix}.json").read_text())
    idx = pd.Index(nodes.index); a, b = idx.get_indexer(seg["a"].to_numpy()), idx.get_indexer(seg["b"].to_numpy())
    xyz = np.rint(nodes[["x", "y", "depth"]].to_numpy(float) * 1e6).astype(np.int64)
    pa, pb = xyz[a], xyz[b]
    swap = (pa[:, 0] > pb[:, 0]) | ((pa[:, 0] == pb[:, 0]) & ((pa[:, 1] > pb[:, 1]) | ((pa[:, 1] == pb[:, 1]) & (pa[:, 2] > pb[:, 2]))))
    lo, hi = np.where(swap[:, None], pb, pa), np.where(swap[:, None], pa, pb)
    df = pd.DataFrame(np.hstack([lo, hi]), columns=list("abcdef"))
    df["r"] = np.rint(seg["radius"].to_numpy(float) * 1e9).astype(np.int64)
    for c in ("kind", "bed", "role"):
        df[c] = seg[c].to_numpy(int)
    xy = nodes[["x", "y"]].to_numpy(float)
    df["mx"], df["my"] = 0.5 * (xy[a, 0] + xy[b, 0]), 0.5 * (xy[a, 1] + xy[b, 1])
    f = meta["field"]; h = f["side"] / 2 + f["margin"]
    return df, (f["centre"][0] - h, f["centre"][1] - h, f["centre"][0] + h, f["centre"][1] + h)

A, boxa = pieces(sys.argv[1]); B, boxb = pieces(sys.argv[2])
box = (max(boxa[0], boxb[0]), max(boxa[1], boxb[1]), min(boxa[2], boxb[2]), min(boxa[3], boxb[3]))
res = {"a": sys.argv[1], "b": sys.argv[2], "what both save": box, "area_mm2": max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])}
keys = list("abcdef")
for name, P, Q in (("a_in_b", A, B), ("b_in_a", B, A)):
    p = P[(P.mx >= box[0]) & (P.mx <= box[2]) & (P.my >= box[1]) & (P.my <= box[3])]
    m = p.merge(Q[keys + ["r", "kind", "bed", "role"]], on=keys, how="left", suffixes=("", "_o"), indicator=True)
    missing = m["_merge"] == "left_only"
    both = ~missing
    other_lumen = both & (m["r"] != m["r_o"]); other_label = both & ((m["kind"] != m["kind_o"]) | (m["bed"] != m["bed_o"]) | (m["role"] != m["role_o"]))
    edge = np.minimum.reduce([m.mx - box[0], box[2] - m.mx, m.my - box[1], box[3] - m.my])
    res[name] = dict(pieces=int(len(p)), without_the_same_piece=int(missing.sum()), with_another_lumen=int(other_lumen.sum()), with_another_label=int(other_label.sum()),
                     farthest_inside_the_edge_um=float(1e3 * edge[missing | other_lumen | other_label].max()) if (missing | other_lumen | other_label).any() else None,
                     by_bed={BEDS[k]: dict(pieces=int((m.bed == k).sum()), without=int((missing & (m.bed == k)).sum()), another_lumen=int((other_lumen & (m.bed == k)).sum())) for k in range(5)},
                     drawn=dict(pieces=int((m.role == 0).sum()), without=int((missing & (m.role == 0)).sum())))
Path(sys.argv[3]).parent.mkdir(parents=True, exist_ok=True)
Path(sys.argv[3]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(sys.argv[1]).name, "|", Path(sys.argv[2]).name, "| both save", [round(v, 2) for v in box], "|", {k: (res[k]["pieces"], res[k]["without_the_same_piece"], res[k]["with_another_lumen"], res[k]["with_another_label"]) for k in ("a_in_b", "b_in_a")})
