"""What the node table of an eye holds on circles about the fovea: the vessels that cross a circle,
by lumen class, with their angle to the radius and their straightness over 200 um.

    crossings(nodes, radii_mm) -> DataFrame, one row per crossing
    run.sh code/treestats.py OUT.json SEED [SEED ...]

The lumen class is that of an eye of average calibre (the lumen divided by the calibre trait of the eye
and, for a vein, by its vein-to-artery trait), so that a class means the same flow in every eye: the
cut of the specification is on flow. The fovea is the origin of the engine's frame.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

CLASSES = ((0.0, 12.0), (12.0, 15.0), (15.0, 18.0), (18.0, 20.0), (20.0, 25.0), (25.0, 1e9))
CLASS_NAMES = ("under 12", "12 to 15", "15 to 18", "18 to 20", "20 to 25", "25 and more")
RADII_MM = (0.30, 0.45, 0.60, 0.80, 1.00, 1.20)
CUT_FLOW = 0.205  # mm2 of tissue: the cut of the specification, 15 um in an eye of average calibre


def average_lumen_um(nodes: pd.DataFrame) -> np.ndarray:
    """Lumen (um) that each row would have in an eye of average calibre."""
    eye = nodes.attrs["anat"]["eye"]
    trait = np.where(nodes["vtype"].to_numpy() == 2, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
    return 2000.0 * nodes["radius"].to_numpy() / trait


def _walk(start: int, step, reach: float, x: np.ndarray, y: np.ndarray) -> list[int]:
    """Rows from `start` along `step` (a function row -> next row or -1) until `reach` mm are covered."""
    out, here, done = [], start, 0.0
    while done < reach:
        nxt = step(here)
        if nxt < 0:
            break
        done += float(np.hypot(x[nxt] - x[here], y[nxt] - y[here]))
        out.append(nxt)
        here = nxt
    return out


def crossings(nodes: pd.DataFrame, radii_mm: tuple = RADII_MM) -> pd.DataFrame:
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    par = nodes["parent"].to_numpy().astype(int)
    flow = nodes["flow"].to_numpy()
    vt = nodes["vtype"].to_numpy().astype(int)
    lumen = 2000.0 * nodes["radius"].to_numpy()
    avg = average_lumen_um(nodes)
    n = len(nodes)
    has = par >= 0
    # the main child of a row: the child of the larger flow, then of the lower row
    main = np.full(n, -1)
    order = np.lexsort((np.arange(n), -flow))
    for row in order[::-1]:
        if has[row]:
            main[par[row]] = row
    r = np.hypot(x, y)
    rp = np.where(has, r[np.maximum(par, 0)], np.nan)
    rows = []
    for radius in radii_mm:
        hit = np.nonzero(has & ((r - radius) * (rp - radius) < 0))[0]
        for row in hit:
            p = par[row]
            # the point of the crossing on the segment
            t = (radius - rp[row]) / (r[row] - rp[row])
            cx, cy = x[p] + t * (x[row] - x[p]), y[p] + t * (y[row] - y[p])
            seg = np.array([x[row] - x[p], y[row] - y[p]])
            radial = np.array([cx, cy]) / max(np.hypot(cx, cy), 1e-12)
            angle = np.degrees(np.arccos(np.clip(abs(float(seg @ radial)) / max(np.hypot(*seg), 1e-12), 0.0, 1.0)))
            # 100 um each way along the tree: up through the parents, down through the main children
            up = [p] + _walk(p, lambda k: par[k], 0.1 - float(np.hypot(cx - x[p], cy - y[p])), x, y)
            down = [row] + _walk(row, lambda k: main[k], 0.1 - float(np.hypot(cx - x[row], cy - y[row])), x, y)
            path = np.array([[x[k], y[k]] for k in up[::-1]] + [[cx, cy]] + [[x[k], y[k]] for k in down])
            s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]
            s0 = s[len(up)]
            lo, hi = s0 - 0.1, s0 + 0.1
            whole = lo >= -1e-12 and hi <= s[-1] + 1e-12
            loc = float("nan")
            if whole:
                ends = np.array([[np.interp(v, s, path[:, 0]), np.interp(v, s, path[:, 1])] for v in (lo, hi)])
                loc = 0.2 / max(float(np.hypot(*(ends[1] - ends[0]))), 1e-12)
            rows.append({"radius_mm": radius, "row": int(row), "vtype": int(vt[row]), "lumen_um": float(lumen[row]), "average_lumen_um": float(avg[row]), "flow_mm2": float(flow[row]), "angle_deg": float(angle), "length_over_chord": loc, "followed_200um": bool(whole), "ends_within_100um": bool(hi > s[-1] + 1e-12)})
    return pd.DataFrame(rows)


def summary(table: pd.DataFrame) -> dict:
    out = {}
    for radius, group in table.groupby("radius_mm"):
        entry = {"all": int(len(group)), "arteries": int((group.vtype == 1).sum()), "veins": int((group.vtype == 2).sum())}
        for (lo, hi), name in zip(CLASSES, CLASS_NAMES):
            pick = group[(group.average_lumen_um >= lo) & (group.average_lumen_um < hi)]
            entry[name] = int(len(pick))
            entry[name + " arteries"] = int((pick.vtype == 1).sum())
        for cut in (12.0, 15.0, 18.0, 20.0):
            kept = group[group.average_lumen_um >= cut]
            below = group[group.average_lumen_um < cut]
            entry[f"kept at {cut:.0f}"] = int(len(kept))
            entry[f"kept at {cut:.0f} arteries"] = int((kept.vtype == 1).sum())
            for name, part in (("kept", kept), ("below", below)):
                ang = part.angle_deg.to_numpy()
                loc = part.length_over_chord.to_numpy()
                entry[f"{name} at {cut:.0f}: angle median"] = float(np.median(ang)) if len(ang) else float("nan")
                entry[f"{name} at {cut:.0f}: within 20 degrees"] = float(np.mean(ang <= 20.0)) if len(ang) else float("nan")
                entry[f"{name} at {cut:.0f}: length over chord median"] = float(np.nanmedian(loc)) if np.isfinite(loc).any() else float("nan")
                entry[f"{name} at {cut:.0f}: straight"] = float(np.mean(loc[np.isfinite(loc)] <= 1.03)) if np.isfinite(loc).any() else float("nan")
                entry[f"{name} at {cut:.0f}: end within 100 um"] = float(part.ends_within_100um.mean()) if len(part) else float("nan")
                entry[f"{name} at {cut:.0f}: lumen median"] = float(part.lumen_um.median()) if len(part) else float("nan")
        out[f"{radius:.2f}"] = entry
    return out


if __name__ == "__main__":
    import eyes

    result = {}
    for seed in [int(s) for s in sys.argv[2:]]:
        nodes = eyes.node_table(seed)
        eye = nodes.attrs["anat"]["eye"]
        result[str(seed)] = {"caliber": eye["caliber"], "vein_to_artery": eye["vein_to_artery"], "faz_radius": eye["faz_radius"], "h_macula": eye["h_macula"], "circles": summary(crossings(nodes))}
        print(seed, "caliber %.3f faz %.3f" % (eye["caliber"], eye["faz_radius"]), {r: (c["all"], c["kept at 15"], c["kept at 20"]) for r, c in result[str(seed)]["circles"].items()}, flush=True)
    json.dump(result, open(sys.argv[1], "w"), indent=1)
