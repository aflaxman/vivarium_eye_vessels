"""Verification, part 1c and part 5a: what the node tables of the eyes hold on circles about the fovea.

My own code (nothing imported from the colleague's `code/`). For each seed the eye is grown with the pinned
engine (`network.generate(seed)`), kept under verify/work/eyes/, and compared with the colleague's kept copy.

A crossing is an intersection of the straight segment parent -> node with the circle (both intersections
are counted when a segment cuts the circle twice). For every crossing: vessel type, lumen as it is in this
eye (2000 x radius), lumen in an eye of average calibre (over the calibre trait, a vein's also over the
vein-to-artery trait), flow, whether the vessel enters the circle towards the leaves of the tree (parent
outside) or leaves it, the angle between the segment and the radius, and the straightness of the course
100 um each way along the tree (towards the root; towards the leaves along the child of the largest flow).

    run.sh verify/code/tree_count.py SEED [SEED ...]   -> verify/work/tree_count.json
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
WORK = HERE / "work"
THEIRS = HERE.parent / "work" / "eyes"
RADII = (0.30, 0.45, 0.60, 0.80, 1.00, 1.20)
CLASSES = ((0, 12), (12, 15), (15, 18), (18, 20), (20, 25), (25, 30), (30, 40), (40, 1e9))


def eye_of(seed: int):
    path = WORK / "eyes" / f"eye{seed}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    from vivarium_eye_vessels.retina import network

    start = time.time()
    nodes = network.generate(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(nodes))
    print(f"grew eye {seed}: {len(nodes)} rows, {time.time() - start:.1f} s", flush=True)
    return nodes


def same_as_theirs(seed: int, nodes) -> dict:
    path = THEIRS / f"eye{seed}.pkl"
    if not path.exists():
        return {"theirs": "absent"}
    other = pickle.loads(path.read_bytes())
    if len(other) != len(nodes):
        return {"rows_mine": len(nodes), "rows_theirs": len(other)}
    out = {"rows": len(nodes)}
    for col in ("x", "y", "radius", "flow"):
        out["max_abs_diff_" + col] = float(np.max(np.abs(nodes[col].to_numpy(float) - other[col].to_numpy(float))))
    out["parents_equal"] = bool((nodes["parent"].to_numpy() == other["parent"].to_numpy()).all())
    out["traits_equal"] = bool(nodes.attrs["anat"]["eye"] == other.attrs["anat"]["eye"])
    return out


def circle_hits(p: np.ndarray, q: np.ndarray, radius: float) -> list[tuple[int, float]]:
    """All (segment, t) with |p + t (q - p)| = radius, 0 <= t < 1 (centre at the origin)."""
    d = q - p
    a = (d * d).sum(1)
    b = 2.0 * (p * d).sum(1)
    c = (p * p).sum(1) - radius * radius
    disc = b * b - 4.0 * a * c
    ok = (disc > 0) & (a > 0)
    out = []
    root = np.sqrt(np.where(ok, disc, 0.0))
    for sign in (-1.0, 1.0):
        t = np.where(ok, (-b + sign * root) / np.where(a > 0, 2.0 * a, 1.0), np.nan)
        for i in np.nonzero(ok & (t >= 0.0) & (t < 1.0))[0]:
            out.append((int(i), float(t[i])))
    return out


def crossings(nodes) -> list[dict]:
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    par = nodes["parent"].to_numpy().astype(int)
    vt = nodes["vtype"].to_numpy().astype(int)
    lumen = 2000.0 * nodes["radius"].to_numpy(float)
    flow = nodes["flow"].to_numpy(float)
    eye = nodes.attrs["anat"]["eye"]
    trait = np.where(vt == 2, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
    average = lumen / trait
    n = len(nodes)
    rows = np.nonzero(par >= 0)[0]
    p = np.c_[x[par[rows]], y[par[rows]]]
    q = np.c_[x[rows], y[rows]]
    # the child of the largest flow of every row (ties: the lower row)
    main = np.full(n, -1)
    best = np.full(n, -np.inf)
    for r in rows:
        if flow[r] > best[par[r]]:
            best[par[r]], main[par[r]] = flow[r], r

    def walk(start_xy, first, step, reach):
        """Points along the tree from start_xy through node `first`, then step(node), until `reach` mm."""
        pts, here, done = [np.array(start_xy)], first, 0.0
        while here >= 0 and done < reach:
            nxt = np.array([x[here], y[here]])
            seg = float(np.hypot(*(nxt - pts[-1])))
            if done + seg >= reach:
                pts.append(pts[-1] + (nxt - pts[-1]) * (reach - done) / max(seg, 1e-15))
                done = reach
                break
            pts.append(nxt)
            done += seg
            here = step(here)
        return pts, done

    out = []
    for radius in RADII:
        for i, t in circle_hits(p, q, radius):
            r = rows[i]
            c = p[i] + t * (q[i] - p[i])
            d = q[i] - p[i]
            radial = c / np.hypot(*c)
            cos = abs(float(d @ radial)) / max(float(np.hypot(*d)), 1e-15)
            enters = bool(np.hypot(*p[i]) > radius)  # the parent end lies outside: the blood of an artery runs inwards
            up, done_up = walk(c, par[r], lambda k: par[k], 0.1)
            down, done_down = walk(c, r, lambda k: main[k], 0.1)
            whole = done_up >= 0.1 - 1e-12 and done_down >= 0.1 - 1e-12
            loc = rms = float("nan")
            if whole:
                path = np.array(up[::-1] + down[1:])
                chord = float(np.hypot(*(path[-1] - path[0])))
                loc = 0.2 / max(chord, 1e-12)
                # root mean square distance of the course from its fitted line, sampled every 5 um
                s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]
                u = np.linspace(0, s[-1], 41)
                pts = np.c_[np.interp(u, s, path[:, 0]), np.interp(u, s, path[:, 1])]
                pts = pts - pts.mean(0)
                _, _, v = np.linalg.svd(pts, full_matrices=False)
                rms = float(np.sqrt(np.mean((pts @ v[1]) ** 2)) * 1000.0)
            out.append({"radius_mm": radius, "row": int(r), "vtype": int(vt[r]), "lumen_um": float(lumen[r]), "average_um": float(average[r]), "flow_mm2": float(flow[r]), "enters": enters, "angle_deg": float(np.degrees(np.arccos(min(cos, 1.0)))), "length_over_chord": loc, "rms_um": rms, "ends_within_100um": bool(done_down < 0.1 - 1e-12)})
    return out


def main(seeds: list[int]) -> None:
    result = {}
    for seed in seeds:
        nodes = eye_of(seed)
        eye = nodes.attrs["anat"]["eye"]
        r_all = np.hypot(nodes["x"].to_numpy(float), nodes["y"].to_numpy(float))
        result[str(seed)] = {"traits": {k: float(v) for k, v in eye.items() if isinstance(v, (int, float))}, "rows": int(len(nodes)), "nearest_node_to_fovea_mm": float(r_all.min()), "against_colleague": same_as_theirs(seed, nodes), "crossings": crossings(nodes)}
        c12 = [c for c in result[str(seed)]["crossings"] if c["radius_mm"] == 1.2]
        print(seed, "caliber %.3f v/a %.3f" % (eye["caliber"], eye["vein_to_artery"]), "same as colleague's:", result[str(seed)]["against_colleague"], "| on 1.2 mm:", len(c12), "of them 15 um and more (average eye):", sum(c["average_um"] >= 15 for c in c12), flush=True)
    (WORK / "tree_count.json").write_text(json.dumps(result) + "\n")


if __name__ == "__main__":
    main([int(s) for s in sys.argv[1:]])
