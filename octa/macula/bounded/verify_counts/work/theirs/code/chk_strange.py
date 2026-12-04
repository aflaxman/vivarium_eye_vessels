# COPY for the bounded experiment. Source: octa/macula/engine_verify/code/strange.py; changed: the import of the check's macula.py (here chk_macula) and nothing else. Only from_trees and from_table are used.
"""What a person might call strange near the macula, as numbers of one eye (my own measures, made to be held
beside the drawings; none of them is a statistic of the package or of the study).

    pyv.sh code/strange.py EYE [EYE ...]   -> work/strange/EYE.json  (unchanged and best variant)

From the trees (work/eyes/*.npz):
  edges_both: plexus edges that hold a row of the table (0.07 mm2 and more) of EACH system, by distance of
  the edge from the fovea; of them those in which one of the two is a vessel (0.485 mm2 and more).
From the node table (work/nodes/*.pkl), by rings about the fovea:
  side_by_side: length (mm) of arterial rows of 15 um and more that have a venous row of 15 um and more within
  40 um and within 30 degrees of their own direction (an artery and a vein that follow each other);
  ends: terminal rows (no child in the table) by lumen, and the widest of them;
  doubling_back: length (mm) of rows of 12 um and more whose course, 150 um towards the root and 150 um along
  the child of the largest flow, has a chord of less than half its length;
  along_zone: length (mm) of rows of 20 um (25 um) and more within 0.15 mm of the eye's mean zone radius and
  more than 60 degrees off the radius;
  texture by ring: forks per mm of vessel, length per mm2 by lumen class, and the share of the length of rows
  under 15 um that lies within 30 degrees of the radius (a sunburst is high, a comb on radial trunks is low).
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import chk_macula as macula
from common import WORK

RINGS = ((0.0, 0.8), (0.8, 1.5), (1.5, 2.0), (2.0, 2.4), (2.4, 2.8), (2.8, 3.4))
ZONES = ((0.0, 1.5), (1.5, 2.4), (2.4, 4.0), (4.0, 1e9))


def from_trees(eye: dict) -> dict:
    pts = eye["pts"]
    out: dict = {}
    edges = {}
    for name in ("a", "v"):
        par, flow, attached = eye[f"par_{name}"], eye[f"flow_{name}"], eye[f"attached_{name}"]
        rows = np.flatnonzero(attached & (par >= 0) & (flow >= 0.07))
        lo, hi = np.minimum(rows, par[rows]), np.maximum(rows, par[rows])
        edges[name] = dict(zip(zip(lo.tolist(), hi.tolist()), flow[rows].tolist()))
    both = [(e, fa, edges["v"][e]) for e, fa in edges["a"].items() if e in edges["v"]]
    mid = np.array([0.5 * (pts[i] + pts[j]) for (i, j), _, _ in both]).reshape(-1, 2)
    dist = np.hypot(mid[:, 0], mid[:, 1])
    fa = np.array([b[1] for b in both])
    fv = np.array([b[2] for b in both])
    on_disc = eye["is_disc"][[e[0] for e, _, _ in both]] | eye["is_disc"][[e[1] for e, _, _ in both]] if both else np.array([], bool)
    for lo, hi in ZONES:
        zone = (dist >= lo) & (dist < hi) & ~on_disc
        key = f"{lo:g}_to_{hi:g}" if hi < 1e8 else f"beyond_{lo:g}"
        out[f"edges_both_{key}"] = int(zone.sum())
        out[f"edges_both_one_a_vessel_{key}"] = int((zone & ((fa >= 0.485) | (fv >= 0.485))).sum())
        out[f"edges_both_both_ge_0.25_{key}"] = int((zone & (fa >= 0.25) & (fv >= 0.25)).sum())
    return out


def from_table(nodes: pd.DataFrame) -> dict:
    a = macula.arrays(nodes)
    x, y, parent, lumen, vtype, rows, main, kids = a["x"], a["y"], a["parent"], a["lumen"], a["vtype"], a["rows"], a["main"], a["kids"]
    px, py, qx, qy = x[parent[rows]], y[parent[rows]], x[rows], y[rows]
    mx, my = 0.5 * (px + qx), 0.5 * (py + qy)
    length = np.hypot(qx - px, qy - py)
    dist = np.hypot(mx, my)
    ux, uy = (qx - px) / np.maximum(length, 1e-15), (qy - py) / np.maximum(length, 1e-15)
    cos_radial = np.abs(ux * mx + uy * my) / np.maximum(dist, 1e-15)
    lum, kind = lumen[rows], vtype[rows]
    out: dict = {}
    # an artery and a vein that follow each other
    art = np.flatnonzero((kind == 1) & (lum >= 15.0) & (dist < 3.4))
    ven = np.flatnonzero((kind == 2) & (lum >= 15.0) & (dist < 3.6))
    flagged = np.zeros(len(rows), bool)
    if len(art) and len(ven):
        tree = cKDTree(np.c_[mx[ven], my[ven]])
        near = tree.query_ball_point(np.c_[mx[art], my[art]], 0.04)
        for i, found in zip(art, near):
            if found:
                j = ven[np.array(found)]
                if (np.abs(ux[i] * ux[j] + uy[i] * uy[j]) >= np.cos(np.radians(30.0))).any():
                    flagged[i] = True
    # doubling back
    r_node = np.hypot(x, y)

    def reach(node: int, step, far: float) -> np.ndarray | None:
        here, left = np.array([x[node], y[node]]), far
        nxt = step(node)
        while nxt >= 0:
            p = np.array([x[nxt], y[nxt]])
            seg = float(np.hypot(*(p - here)))
            if seg >= left:
                return here + (p - here) * (left / max(seg, 1e-15))
            left -= seg
            here = p
            nxt = step(nxt)
        return None

    back = np.zeros(len(rows), bool)
    for k in np.flatnonzero((lum >= 12.0) & (dist < 3.4)):
        node = int(rows[k])
        up = reach(node, lambda n: int(parent[n]), 0.15)
        down = reach(node, lambda n: int(main[n]), 0.15)
        if up is not None and down is not None and float(np.hypot(*(up - down))) < 0.15:
            back[k] = True
    faz = float(nodes.attrs["anat"]["eye"]["faz_radius"])
    terminal = kids[rows] == 0
    for lo, hi in RINGS:
        ring = (dist >= lo) & (dist < hi)
        key = f"{lo:g}_to_{hi:g}"
        area = np.pi * (hi * hi - lo * lo)
        out[f"side_by_side_mm_{key}"] = float(length[ring & flagged].sum())
        out[f"side_by_side_ge20_mm_{key}"] = float(length[ring & flagged & (lum >= 20)].sum())
        out[f"artery_ge15_mm_{key}"] = float(length[ring & (kind == 1) & (lum >= 15)].sum())
        out[f"doubling_back_mm_{key}"] = float(length[ring & back].sum())
        out[f"ends_{key}"] = int((ring & terminal).sum())
        out[f"ends_ge15_{key}"] = int((ring & terminal & (lum >= 15)).sum())
        out[f"ends_ge20_{key}"] = int((ring & terminal & (lum >= 20)).sum())
        out[f"widest_end_um_{key}"] = float(lum[ring & terminal].max()) if (ring & terminal).any() else 0.0
        node_ring = (r_node >= lo) & (r_node < hi)
        out[f"forks_per_mm_{key}"] = float((node_ring & (kids >= 2)).sum() / max(length[ring].sum(), 1e-9))
        out[f"mm_per_mm2_{key}"] = float(length[ring].sum() / area)
        out[f"mm_per_mm2_lt15_{key}"] = float(length[ring & (lum < 15)].sum() / area)
        out[f"mm_per_mm2_15to20_{key}"] = float(length[ring & (lum >= 15) & (lum < 20)].sum() / area)
        out[f"mm_per_mm2_ge20_{key}"] = float(length[ring & (lum >= 20)].sum() / area)
        thin = ring & (lum < 15)
        out[f"thin_radial_share_{key}"] = float(length[thin & (cos_radial >= np.cos(np.radians(30.0)))].sum() / max(length[thin].sum(), 1e-9))
        out[f"thin_round_share_{key}"] = float(length[thin & (cos_radial < 0.5)].sum() / max(length[thin].sum(), 1e-9))
        wide = ring & (lum >= 20)
        out[f"wide_round_share_{key}"] = float(length[wide & (cos_radial < 0.5)].sum() / max(length[wide].sum(), 1e-9))
    near_zone = dist < faz + 0.15
    for cut in (15.0, 20.0, 25.0):
        out[f"along_zone_mm_ge{cut:.0f}"] = float(length[near_zone & (lum >= cut) & (cos_radial < 0.5)].sum())
        out[f"near_zone_mm_ge{cut:.0f}"] = float(length[near_zone & (lum >= cut)].sum())
    return out


def main(eyes: list[str]) -> None:
    (WORK / "strange").mkdir(exist_ok=True)
    for eye in eyes:
        result = {}
        for mode in ("base", "best"):
            trees = dict(np.load(WORK / "eyes" / f"{eye}__{mode}.npz"))
            nodes = pd.read_pickle(WORK / "nodes" / f"{eye}__{mode}.pkl")
            result[mode] = {**from_trees(trees), **from_table(nodes)}
        (WORK / "strange" / f"{eye}.json").write_text(json.dumps(result, indent=1))
        print(eye, "done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
