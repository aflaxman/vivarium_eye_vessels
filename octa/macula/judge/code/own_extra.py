"""More of the judge's own counts on a written network and on the plans.

    harness/py.sh code/own_extra.py crossings NAME [NAME ...]     -> out/own_extra.json
        drawn pieces of one kind that cross each other (pieces that share a node or lie on one straight row left out),
        over field and margin; and the lengths of the design's own pieces by average lumen
    protos/py_dissolve.sh code/own_extra.py stems SEED [SEED ...]  -> out/own_extra.json  (lengths of the stems of an eye)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

J = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))


def self_crossings(xy: np.ndarray, a: np.ndarray, b: np.ndarray) -> int:
    """Pairs of pieces (a[i], b[i]) that cross strictly inside both and share no node."""
    pa, pb = xy[a], xy[b]
    mid, half = 0.5 * (pa + pb), 0.5 * np.hypot(*(pb - pa).T)
    tree = cKDTree(mid)
    pairs = tree.query_pairs(2.0 * float(half.max()) + 1e-9, output_type="ndarray")
    if len(pairs) == 0:
        return 0
    i, j = pairs[:, 0], pairs[:, 1]
    apart = (a[i] != a[j]) & (a[i] != b[j]) & (b[i] != a[j]) & (b[i] != b[j])
    i, j = i[apart], j[apart]
    d, e, w = pb[i] - pa[i], pb[j] - pa[j], pa[j] - pa[i]
    den = d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]
    ok = np.abs(den) > 1e-18
    den = np.where(ok, den, 1.0)
    t = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den
    u = (w[:, 0] * d[:, 1] - w[:, 1] * d[:, 0]) / den
    return int((ok & (t > 1e-9) & (t < 1 - 1e-9) & (u > 1e-9) & (u < 1 - 1e-9)).sum())


def crossings(name: str) -> dict:
    design, seed = name.split("_")
    prefix = J / "networks" / f"{design}_eye{seed}"
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    xy = nodes[["x", "y"]].to_numpy(float)
    a, b, role, kind, radius = seg["a"].to_numpy(int), seg["b"].to_numpy(int), seg["role"].to_numpy(int), seg["kind"].to_numpy(int), seg["radius"].to_numpy(float)
    own_roles = [k for k, n in enumerate(meta["roles"]) if n in set(meta.get("tree_roles") or [])]
    drawn = np.isin(role, [0] + own_roles)
    e = meta["anat"]["eye"]
    average = 2000.0 * radius / np.where(kind == 2, e["caliber"] * e["vein_to_artery"], e["caliber"])
    out: dict = {}
    for k, label in ((1, "arterial"), (2, "venous")):
        sel = np.flatnonzero(drawn & (kind == k))
        out[f"drawn {label} pieces (field and margin)"] = int(len(sel))
        out[f"pairs of drawn {label} pieces that cross"] = self_crossings(xy, a[sel], b[sel])
    own = np.isin(role, own_roles)
    length = np.hypot(*(xy[a] - xy[b]).T)
    (cx, cy), half = meta["field"]["centre"], meta["field"]["side"] / 2
    inside = (np.abs(0.5 * (xy[a, 0] + xy[b, 0]) - cx) <= half) & (np.abs(0.5 * (xy[a, 1] + xy[b, 1]) - cy) <= half)
    if own.any():
        out["the design's own pieces in the 3 mm field: mm/mm2 under 10 / 10 to 12 / 12 to 15 / 15 to 18 / 18 um and more (average lumen)"] = [round(float(length[own & inside & (average >= lo) & (average < hi)].sum() / (2 * half) ** 2), 3) for lo, hi in ((0, 10), (10, 12), (12, 15), (15, 18), (18, 1e9))]
        out["thinnest and widest of them (um, the lumen the eye has)"] = [round(float(2000 * radius[own].min()), 2), round(float(2000 * radius[own].max()), 2)]
    return out


def stems(seed: int) -> dict:
    sys.path.insert(0, str(J / "protos" / "dissolve"))
    import grow

    grow.CACHE = J / "harness" / "work" / "eyes"
    import plan as PL

    p = PL.eye_plan(seed)
    t = p["table"]
    stem = t["stem"].to_numpy()
    parent = t["parent"].to_numpy()
    along = t["along"].to_numpy(float) if "along" in t else None
    x, y = t["x"].to_numpy(float), t["y"].to_numpy(float)
    has = parent >= 0
    length = np.where(has, np.hypot(x - x[np.maximum(parent, 0)], y - y[np.maximum(parent, 0)]), 0.0)
    children = np.bincount(parent[has], minlength=len(t))
    tip = stem & (children == 0)
    foot = stem & ~stem[np.maximum(parent, 0)]
    # every stem piece knows its foot: walk down from the feet
    root = np.full(len(t), -1)
    order = np.argsort(_depth(parent), kind="stable")
    for k in order:
        if stem[k]:
            root[k] = k if foot[k] else root[parent[k]]
    way = np.zeros(len(t))
    for k in order:
        if stem[k]:
            way[k] = length[k] + (0.0 if foot[k] else way[parent[k]])
    longest = np.zeros(len(t))
    np.maximum.at(longest, root[stem], way[stem])
    per_stem = longest[foot]
    node = p["node_table"]
    kept_origin = set(t["origin"].to_numpy()[~stem].tolist())
    npar = node["parent"].to_numpy()
    nlen = np.where(npar >= 0, np.hypot(node["x"].to_numpy() - node["x"].to_numpy()[np.maximum(npar, 0)], node["y"].to_numpy() - node["y"].to_numpy()[np.maximum(npar, 0)]), 0.0)
    not_kept = np.array([k not in kept_origin for k in range(len(node))]) & (npar >= 0)
    r = np.hypot(x, y)
    ring = (r >= 0.5) & (r <= 1.4)
    area = np.pi * (1.4**2 - 0.5**2)
    vt = t["vtype"].to_numpy()
    return {"stems": int(foot.sum()), "length of a stem from its foot to its farthest tip (um): median, 90 %, longest": [round(float(1000 * np.median(per_stem)), 1), round(float(1000 * np.quantile(per_stem, 0.9)), 1), round(float(1000 * per_stem.max()), 1)],
            "tips per stem (mean)": round(float(tip.sum() / max(foot.sum(), 1)), 2), "length of all stems (mm)": round(float(length[stem].sum()), 1), "length of the rows of the node table that are not kept (mm)": round(float(nlen[not_kept].sum()), 1),
            "stems per mm2 of the ring where they leave a kept vessel: arterial, venous": [round(float((foot & ring & (vt == 1)).sum() / area), 2), round(float((foot & ring & (vt == 2)).sum() / area), 2)]}


def _depth(parent: np.ndarray) -> np.ndarray:
    depth = np.zeros(len(parent), int)
    current = parent.copy()
    todo = np.flatnonzero(parent >= 0)
    while len(todo):
        depth[todo] += 1
        current[todo] = parent[current[todo]]
        todo = todo[current[todo] >= 0]
    return depth


if __name__ == "__main__":
    path = J / "out" / "own_extra.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    if sys.argv[1] == "crossings":
        for name in sys.argv[2:]:
            done[f"crossings {name}"] = crossings(name)
            print(name, json.dumps(done[f"crossings {name}"]), flush=True)
    else:
        for s in sys.argv[2:]:
            done[f"stems {s}"] = stems(int(s))
            print(s, json.dumps(done[f"stems {s}"]), flush=True)
    path.write_text(json.dumps(done, indent=1) + "\n")
