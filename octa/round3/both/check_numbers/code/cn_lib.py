"""check_numbers: my own reader of a network, my own matching of pieces between networks, my own parts.

Nothing here is taken from the stage's or an earlier judge's scripts. A piece is matched between two networks by the
coordinates of its two ends (x, y, depth rounded to 1 nm, the order of the ends ignored); a piece that has no such
partner is held against the unmatched pieces of the other network once more by geometry (its middle within 10 nm of a
piece of the same bed there: "cut otherwise", e.g. by a node that a link or a tie put on it)."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

BEDS = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}
LINK = 11  # role: capillary between the nerve fibre bed and the superficial bed


def load(prefix: str) -> dict:
    n = pd.read_parquet(prefix + "_nodes.parquet")
    s = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    assert np.array_equal(n.index.to_numpy(), np.arange(len(n))), "node ids are expected to be 0 .. n-1"
    x, y, z = (n[c].to_numpy(float) for c in ("x", "y", "depth"))
    a, b = s["a"].to_numpy(np.int64), s["b"].to_numpy(np.int64)
    d = dict(prefix=prefix, meta=meta, x=x, y=y, z=z, a=a, b=b, radius=s["radius"].to_numpy(float), kind=s["kind"].to_numpy(int),
             bed=s["bed"].to_numpy(int), role=s["role"].to_numpy(int), link=s["link"].to_numpy(np.int64))
    d["len3"] = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
    d["mx"], d["my"], d["mz"] = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
    d["drawn"] = d["role"] == 0
    f = meta["field"]
    d["cx"], d["cy"], d["side"], d["margin"] = float(f["centre"][0]), float(f["centre"][1]), float(f["side"]), float(f["margin"])
    d["proper"] = (np.abs(d["mx"] - d["cx"]) <= d["side"] / 2) & (np.abs(d["my"] - d["cy"]) <= d["side"] / 2)
    d["nkey"] = np.column_stack([np.rint(x * 1e6), np.rint(y * 1e6), np.rint(z * 1e6)]).astype(np.int64)
    return d


def give_ids(nets: list[dict]) -> None:
    """One number per node place over all the networks given, and one per piece (the two places, order ignored)."""
    allk = np.vstack([n["nkey"] for n in nets])
    _, inv = np.unique(allk, axis=0, return_inverse=True)
    inv = np.asarray(inv).ravel()
    big = int(inv.max()) + 2
    at = 0
    for n in nets:
        g = inv[at : at + len(n["x"])]
        at += len(n["x"])
        ga, gb = g[n["a"]], g[n["b"]]
        n["gid"] = g
        n["pid"] = np.minimum(ga, gb) * big + np.maximum(ga, gb)


def point_segment(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    d = b - a
    t = np.clip(((p - a) * d).sum(axis=1) / np.maximum((d * d).sum(axis=1), 1e-30), 0.0, 1.0)
    return np.sqrt(((a + t[:, None] * d - p) ** 2).sum(axis=1))


def ends3(n: dict, idx: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a, b = n["a"][idx], n["b"][idx]
    return np.column_stack([n["x"][a], n["y"][a], n["z"][a]]), np.column_stack([n["x"][b], n["y"][b], n["z"][b]])


def only_in(first: dict, second: dict, tol: float = 1e-5) -> tuple[np.ndarray, np.ndarray]:
    """(lonely, cut_otherwise) over the pieces of `first`: no partner in `second` by its ends; and, of those, the pieces whose
    middle lies on an unmatched piece of the same bed of `second` (the same vessel with a node more or less)."""
    lonely = ~np.isin(first["pid"], second["pid"])
    cut = np.zeros(len(lonely), bool)
    other = np.flatnonzero(~np.isin(second["pid"], first["pid"]))
    mine = np.flatnonzero(lonely)
    if len(other) and len(mine):
        oa, ob = ends3(second, other)
        om = 0.5 * (oa + ob)
        half = 0.5 * second["len3"][other]
        tree = cKDTree(om)
        ma, mb = ends3(first, mine)
        mm = 0.5 * (ma + mb)
        # candidates in rising classes of length so that the ball stays small
        for lo, hi in ((0.0, 0.02), (0.02, 0.1), (0.1, 10.0)):
            cls = np.flatnonzero((second["len3"][other] > lo) & (second["len3"][other] <= hi))
            if not len(cls):
                continue
            sub = cKDTree(om[cls])
            pairs = sub.query_ball_point(mm, hi / 2 + tol)
            rows = np.repeat(np.arange(len(mine)), [len(p) for p in pairs])
            if not len(rows):
                continue
            cols = cls[np.concatenate([np.asarray(p, np.int64) for p in pairs if len(p)])]
            same_bed = first["bed"][mine[rows]] == second["bed"][other[cols]]
            dist = point_segment(mm[rows], oa[cols], ob[cols])
            hit = same_bed & (dist <= tol)
            cut[mine[np.unique(rows[hit])]] = True
    return lonely, cut


def parts(n: dict, sel: np.ndarray) -> list[dict]:
    """The pieces `sel` (indices) of one network in parts that hang together through shared nodes."""
    if not len(sel):
        return []
    a, b = n["a"][sel], n["b"][sel]
    nodes, inv = np.unique(np.r_[a, b], return_inverse=True)
    k = len(sel)
    count, lab_node = csgraph.connected_components(sparse.coo_matrix((np.ones(k), (inv[:k], inv[k:])), shape=(len(nodes), len(nodes))), directed=False)
    lab = lab_node[inv[:k]]
    out = []
    for p in range(count):
        s = sel[lab == p]
        nn = nodes[lab_node == p]
        xs, ys = n["x"][nn], n["y"][nn]
        ang = np.linspace(0.0, np.pi, 32, endpoint=False)
        proj = xs[:, None] * np.cos(ang) + ys[:, None] * np.sin(ang)
        pa, pb = ends3(n, s)
        near = point_segment(np.zeros((len(s), 2)), pa[:, :2], pb[:, :2])
        L = n["len3"][s]
        out.append(dict(mm=float(L.sum()), mm_field_proper=float(L[n["proper"][s]].sum()), pieces=int(len(s)), nodes=nn, idx=s,
                        box_diagonal_mm=float(np.hypot(np.ptp(xs), np.ptp(ys))), across_mm=float(np.ptp(proj, axis=0).max()),
                        x=float(np.average(n["mx"][s], weights=np.maximum(L, 1e-12))), y=float(np.average(n["my"][s], weights=np.maximum(L, 1e-12))),
                        nearest_to_fovea_mm=float(near.min()), by_bed={BEDS[int(k_)]: float(L[n["bed"][s] == k_].sum()) for k_ in np.unique(n["bed"][s])}))
    out.sort(key=lambda d: -d["mm"])
    return out


def strip(part: dict) -> dict:
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in part.items() if k not in ("nodes", "idx")}
