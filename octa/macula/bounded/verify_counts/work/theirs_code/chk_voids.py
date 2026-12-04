# COPY for the bounded experiment. Source: octa/macula/engine_verify/code/voids.py; changed: the import of the check's table of eyes (not used here) and nothing else. Only measure(nodes, faz) is used.
"""How much tissue near the fovea is left without a drawn vessel: the free region about the fovea against the
planned avascular zone of the eye, and the voids between rows, unchanged eye and best variant. My own measure.

    pyv.sh code/voids.py EYE [EYE ...]    -> work/voids/EYE.json ; with no argument: the table work/voids_table.md

- free region: in each of 72 directions (sectors of 5 degrees) the distance from the fovea to the nearest point
  of any row of the table; its excess over the radius of the planned zone there (the engine's own outline,
  from plexus.anatomy of the seed); the area that the fovea "sees" free (the sum of the sectors) over the area
  of the planned zone;
- voids: for points of a 20 um grid outside the planned zone, the distance to the nearest point of a row
  (rows sampled every 10 um), by ring about the fovea: mean, 95th percentile, largest, and the share of the
  tissue farther than 150 um and than 250 um from any row. The same for rows of 20 um and more.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from common import WORK

EYES: dict = {}
from vivarium_eye_vessels.retina import plexus

RINGS = ((0.0, 0.8), (0.8, 1.5), (1.5, 2.0), (2.0, 2.4), (2.4, 3.0))


def samples(nodes: pd.DataFrame, least_um: float = 0.0) -> np.ndarray:
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    parent = nodes["parent"].to_numpy().astype(int)
    lumen = 2000.0 * nodes["radius"].to_numpy(float)
    rows = np.flatnonzero((parent >= 0) & (lumen >= least_um))
    p, q = np.c_[x[parent[rows]], y[parent[rows]]], np.c_[x[rows], y[rows]]
    near = (np.abs(q[:, 0]) < 3.5) & (np.abs(q[:, 1]) < 3.5)
    p, q = p[near], q[near]
    length = np.hypot(*(q - p).T)
    pieces = np.maximum(np.ceil(length / 0.01).astype(int), 1)
    out = [q]
    for k in range(1, int(pieces.max()) + 1):
        sel = pieces >= k
        t = ((k - 0.5) / pieces[sel])[:, None]
        out.append(p[sel] + t * (q[sel] - p[sel]))
    return np.vstack(out)


def measure(nodes: pd.DataFrame, faz: dict) -> dict:
    out: dict = {}
    pts = samples(nodes)
    r = np.hypot(pts[:, 0], pts[:, 1])
    theta = np.arctan2(pts[:, 1], pts[:, 0])
    sectors = 72
    which = np.floor((theta + np.pi) / (2 * np.pi) * sectors).astype(int) % sectors
    nearest = np.full(sectors, np.inf)
    np.minimum.at(nearest, which, r)
    mid = -np.pi + (np.arange(sectors) + 0.5) * 2 * np.pi / sectors
    planned = plexus._faz_outline(np.c_[np.cos(mid), np.sin(mid)], faz)
    gap = nearest - planned
    out["planned_radius_mean"] = float(planned.mean())
    out["free_radius_mean"] = float(nearest.mean())
    out["free_radius_max"] = float(nearest.max())
    out["gap_mean"] = float(gap.mean())
    out["gap_max"] = float(gap.max())
    out["gap_min"] = float(gap.min())
    out["sectors_gap_over_0.15"] = int((gap > 0.15).sum())
    out["sectors_gap_over_0.30"] = int((gap > 0.30).sum())
    out["free_area_over_planned"] = float((nearest**2).sum() / (planned**2).sum())
    # voids on a grid
    g = np.arange(-3.0, 3.0001, 0.02)
    gx, gy = np.meshgrid(g, g)
    grid = np.c_[gx.ravel(), gy.ravel()]
    gr = np.hypot(grid[:, 0], grid[:, 1])
    outside = gr >= plexus._faz_outline(grid, faz)
    for name, least in (("all", 0.0), ("ge20", 20.0)):
        tree = cKDTree(samples(nodes, least))
        dist, _ = tree.query(grid)
        for lo, hi in RINGS:
            ring = outside & (gr >= lo) & (gr < hi)
            d = dist[ring]
            key = f"{name}_{lo:g}_to_{hi:g}"
            out[f"void_mean_{key}"] = float(d.mean())
            out[f"void_p95_{key}"] = float(np.percentile(d, 95))
            out[f"void_max_{key}"] = float(d.max())
            out[f"void_share_over_0.15_{key}"] = float((d > 0.15).mean())
            out[f"void_share_over_0.25_{key}"] = float((d > 0.25).mean())
    return out


def table() -> None:
    eyes = [e for e in EYES if (WORK / "voids" / f"{e}.json").exists() and not e.endswith("c") and e != "11c_cut"]
    R = {e: json.loads((WORK / "voids" / f"{e}.json").read_text()) for e in eyes}
    lines = [
        f"# Tissue without a drawn vessel near the fovea: unchanged eye against best variant, {len(eyes)} eyes of the default plexus",
        "",
        "| quantity | unchanged, mean (SD) | best, mean (SD) | best - unchanged, mean (SD of the differences) | falls / rises | over its standard error |",
        "|---|---|---|---|---|---|",
    ]
    out = {}
    for k in R[eyes[0]]["base"]:
        a = np.array([R[e]["base"][k] for e in eyes], float)
        b = np.array([R[e]["best"][k] for e in eyes], float)
        d = b - a
        se = d.std(ddof=1) / np.sqrt(len(d))
        out[k] = dict(base=a.mean(), best=b.mean(), diff=d.mean(), diff_sd=d.std(ddof=1), falls=int((d < 0).sum()), rises=int((d > 0).sum()), per_eye_base=a.tolist(), per_eye_best=b.tolist())
        lines.append(f"| {k} | {a.mean():.3f} ({a.std(ddof=1):.3f}) | {b.mean():.3f} ({b.std(ddof=1):.3f}) | {d.mean():+.3f} ({d.std(ddof=1):.3f}) | {(d < 0).sum()} / {(d > 0).sum()} | {d.mean() / se if se > 0 else float('nan'):+.1f} |")
    lines += ["", "Per eye, the free region about the fovea (mm): planned radius (mean over directions); nearest row, mean over directions, unchanged -> best; largest excess over the planned outline in any direction, unchanged -> best; free area over planned area, unchanged -> best", ""]
    for e in eyes:
        a, b = R[e]["base"], R[e]["best"]
        lines.append(f"- {e}: planned {a['planned_radius_mean']:.3f}; nearest row {a['free_radius_mean']:.3f} -> {b['free_radius_mean']:.3f}; largest excess {a['gap_max']:.3f} -> {b['gap_max']:.3f}; area ratio {a['free_area_over_planned']:.2f} -> {b['free_area_over_planned']:.2f}")
    (WORK / "voids_table.md").write_text("\n".join(lines) + "\n")
    (WORK / "voids_table.json").write_text(json.dumps(out, indent=1))
    print("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        table()
    else:
        (WORK / "voids").mkdir(exist_ok=True)
        for eye in sys.argv[1:]:
            seed, params = EYES[eye]
            anat = plexus.anatomy(np.random.default_rng(seed), plexus.parameters(params))
            result = {}
            for mode in ("base", "best"):
                nodes = pd.read_pickle(WORK / "nodes" / f"{eye}__{mode}.pkl")
                assert abs(nodes.attrs["anat"]["eye"]["faz_radius"] - anat["eye"]["faz_radius"]) < 1e-12
                result[mode] = measure(nodes, anat["faz"])
            (WORK / "voids" / f"{eye}.json").write_text(json.dumps(result, indent=1))
            print(eye, "free radius", round(result["base"]["free_radius_mean"], 3), "->", round(result["best"]["free_radius_mean"], 3), flush=True)
