"""Independent re-measurement of the headline numbers of code_integration.md.

Written from the definitions in the report (sections "How it was measured", 1, 2 and 3),
not from the author's scripts. Geometry routines are exact where the report samples:
distances are point-to-segment distances, lengths in a field are clipped segment lengths.
"""

from __future__ import annotations

import pickle
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, network, plexus

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
OUT = HERE / "out"
CLASSES = (("lt15", 0.0, 15.0), ("15to30", 15.0, 30.0), ("30to60", 30.0, 60.0), ("gt60", 60.0, 1e9))


# ----------------------------------------------------------------------------
# eyes
# ----------------------------------------------------------------------------
def grow(seed: int, timing: dict | None = None) -> tuple[dict, pd.DataFrame]:
    """The finished growth state and the node table of a default eye, cached."""
    path = CACHE / f"eye_{seed}.pkl"
    if path.exists():
        with open(path, "rb") as f:
            state, nodes = pickle.load(f)
        return state, nodes
    t0 = time.perf_counter()
    state = plexus.run(seed)
    t1 = time.perf_counter()
    nodes = network.vessel_network(state, seed)
    t2 = time.perf_counter()
    if timing is not None:
        timing.update(growth_s=t1 - t0, geometry_s=t2 - t1, steps=int(state["step"]))
    CACHE.mkdir(exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump((state, nodes), f)
    with open(CACHE / f"timing_{seed}.txt", "w") as f:
        f.write(f"{t1 - t0:.3f} {t2 - t1:.3f} {int(state['step'])}\n")
    return state, nodes


def fields_of(state: dict) -> dict[str, tuple[float, float, float]]:
    """name -> (centre x, centre y, half side) in mm."""
    disc = np.asarray(state["anat"]["disc"], dtype=float)
    r = 6.0 / np.sqrt(2.0)
    return {
        "fovea_3mm": (0.0, 0.0, 1.5),
        "fovea_6mm": (0.0, 0.0, 3.0),
        "disc_4p5mm": (float(disc[0]), float(disc[1]), 2.25),
        "temporal_superior_3mm": (-r, r, 1.5),
    }


def in_field(xy: np.ndarray, field: tuple[float, float, float]) -> np.ndarray:
    cx, cy, half = field
    return (np.abs(xy[:, 0] - cx) <= half) & (np.abs(xy[:, 1] - cy) <= half)


# ----------------------------------------------------------------------------
# the node table as arrays
# ----------------------------------------------------------------------------
class Net:
    def __init__(self, nodes: pd.DataFrame) -> None:
        self.nodes = nodes
        index = nodes.index.to_numpy()
        self.n = len(nodes)
        parent_id = nodes["parent"].to_numpy()
        row_of = pd.Series(np.arange(self.n), index=index)
        self.parent = np.where(parent_id >= 0, row_of.reindex(parent_id).to_numpy(), -1)
        self.parent = np.nan_to_num(self.parent, nan=-1).astype(np.int64)
        self.xy = nodes[["x", "y"]].to_numpy(dtype=float)
        self.radius = nodes["radius"].to_numpy(dtype=float)
        self.diam_um = 2000.0 * self.radius
        self.vtype = nodes["vtype"].to_numpy()
        self.flow = nodes["flow"].to_numpy(dtype=float)
        self.site = nodes["site"].to_numpy()
        has = self.parent >= 0
        self.n_children = np.bincount(self.parent[has], minlength=self.n)
        self.terminal = self.n_children == 0
        self.branch = self.n_children >= 2
        # segments: one per node with a parent, from the parent to the node
        self.seg_node = np.flatnonzero(has)
        self.p0 = self.xy[self.parent[self.seg_node]]
        self.p1 = self.xy[self.seg_node]
        self.seg_len = np.hypot(*(self.p1 - self.p0).T)
        self.seg_diam = self.diam_um[self.seg_node]
        self.seg_type = self.vtype[self.seg_node]


# ----------------------------------------------------------------------------
# exact distances from points to a set of segments
# ----------------------------------------------------------------------------
class SegmentSet:
    """Distance queries against segments, exact up to the choice of candidates.

    Every segment is represented by points at most ``spacing`` apart (its two ends among
    them). For a query the ``k`` nearest points name candidate segments, and the distance
    is the exact distance to those segments. A segment that is the true nearest but not
    among the candidates is closer than the nearest candidate point by at most
    sqrt(d^2 + (spacing/2)^2) - d, which for spacing 2.5 um is 1.25 um at d = 0 and
    0.02 um at d = 40 um.
    """

    def __init__(self, p0: np.ndarray, p1: np.ndarray, spacing: float = 0.0025) -> None:
        self.p0, self.p1 = p0, p1
        length = np.hypot(*(p1 - p0).T)
        pieces = np.maximum(np.ceil(length / spacing), 1).astype(np.int64)
        seg = np.repeat(np.arange(len(p0)), pieces + 1)
        first = np.cumsum(pieces + 1) - (pieces + 1)
        k = np.arange(len(seg)) - first[seg]
        frac = k / pieces[seg]
        self.pts = p0[seg] + frac[:, None] * (p1[seg] - p0[seg])
        self.seg = seg
        self.tree = cKDTree(self.pts)

    def distance(self, q: np.ndarray, k: int = 6, return_segment: bool = False):
        if len(self.p0) == 0:
            d = np.full(len(q), np.inf)
            return (d, np.full(len(q), -1)) if return_segment else d
        k = min(k, len(self.pts))
        _, idx = self.tree.query(q, k=k)
        if k == 1:
            idx = idx[:, None]
        best = np.full(len(q), np.inf)
        best_seg = np.full(len(q), -1, dtype=np.int64)
        for j in range(k):
            s = self.seg[idx[:, j]]
            d = point_segment_distance(q, self.p0[s], self.p1[s])
            better = d < best
            best[better] = d[better]
            best_seg[better] = s[better]
        return (best, best_seg) if return_segment else best


def point_segment_distance(q: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    denom = (ab * ab).sum(axis=1)
    t = ((q - a) * ab).sum(axis=1) / np.where(denom > 0, denom, 1.0)
    t = np.clip(t, 0.0, 1.0)
    return np.hypot(*(q - (a + t[:, None] * ab)).T)


# ----------------------------------------------------------------------------
# clipping of segments to a square (Liang-Barsky)
# ----------------------------------------------------------------------------
def clipped_length(p0: np.ndarray, p1: np.ndarray, field: tuple[float, float, float]) -> np.ndarray:
    cx, cy, half = field
    d = p1 - p0
    t_in = np.zeros(len(p0))
    t_out = np.ones(len(p0))
    for axis, lo, hi in ((0, cx - half, cx + half), (1, cy - half, cy + half)):
        delta = d[:, axis]
        start = p0[:, axis]
        with np.errstate(divide="ignore", invalid="ignore"):
            t_lo = (lo - start) / delta
            t_hi = (hi - start) / delta
        enter = np.where(delta > 0, t_lo, np.where(delta < 0, t_hi, -np.inf))
        leave = np.where(delta > 0, t_hi, np.where(delta < 0, t_lo, np.inf))
        parallel_outside = (delta == 0) & ((start < lo) | (start > hi))
        enter = np.where(parallel_outside, np.inf, enter)
        t_in = np.maximum(t_in, enter)
        t_out = np.minimum(t_out, leave)
    share = np.clip(t_out - t_in, 0.0, None)
    return share * np.hypot(d[:, 0], d[:, 1])


# ----------------------------------------------------------------------------
# the planned avascular zone
# ----------------------------------------------------------------------------
def faz_radius_at(theta: np.ndarray, faz: dict) -> np.ndarray:
    """Radius of the planned outline in the direction theta (the package's own outline)."""
    q = np.column_stack([np.cos(theta), np.sin(theta)])
    return plexus._faz_outline(q, faz)


def inside_faz(xy: np.ndarray, faz: dict) -> np.ndarray:
    r = np.hypot(xy[:, 0], xy[:, 1])
    with np.errstate(invalid="ignore"):
        outline = plexus._faz_outline(xy, faz)
    return r < outline


def faz_area(faz: dict, n: int = 20000) -> float:
    theta = (np.arange(n) + 0.5) * 2 * np.pi / n
    r = faz_radius_at(theta, faz)
    return float(0.5 * (r * r).sum() * 2 * np.pi / n)


def pct(values: np.ndarray, qs=(50, 90, 99)) -> dict[str, float]:
    values = np.asarray(values, dtype=float)
    if len(values) == 0:
        return {**{f"p{q}": float("nan") for q in qs}, "max": float("nan"), "n": 0}
    out = {("median" if q == 50 else f"p{q}"): float(np.percentile(values, q)) for q in qs}
    out["max"] = float(values.max())
    out["min"] = float(values.min())
    out["n"] = int(len(values))
    return out
