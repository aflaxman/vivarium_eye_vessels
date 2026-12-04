"""What a label cut at 15 um (20 um) of average lumen would keep in the 3 x 3 mm field at the fovea, on the
node tables of the eyes 6001 to 6008, unchanged and best: kept length (mm/mm2) and proper crossings of a
kept artery with a kept vein. My own code; the study's numbers for the same eyes: 4.13 -> 3.46 mm/mm2 and
20.8 -> 14.2 crossings at 15 um; 2.42 -> 2.27 and 4.0 -> 4.2 at 20 um.   -> work/labels.json"""
import json

import numpy as np
import pandas as pd

from common import MACULA_EYES, WORK

out = {}
for eye in MACULA_EYES:
    out[eye] = {}
    for mode in ("base", "best"):
        n = pd.read_pickle(WORK / "nodes" / f"{eye}__{mode}.pkl")
        x, y = n["x"].to_numpy(float), n["y"].to_numpy(float)
        par = n["parent"].to_numpy().astype(int)
        vt = n["vtype"].to_numpy().astype(int)
        traits = n.attrs["anat"]["eye"]
        average = 2000.0 * n["radius"].to_numpy(float) / np.where(vt == 2, traits["caliber"] * traits["vein_to_artery"], traits["caliber"])
        rows = np.flatnonzero(par >= 0)
        ax, ay, bx, by = x[par[rows]], y[par[rows]], x[rows], y[rows]
        inside = (np.abs(0.5 * (ax + bx)) <= 1.5) & (np.abs(0.5 * (ay + by)) <= 1.5)
        length = np.hypot(bx - ax, by - ay)
        cell = {}
        for cut in (15.0, 20.0):
            kept = inside & (average[rows] >= cut)
            a = np.flatnonzero(kept & (vt[rows] == 1))
            v = np.flatnonzero(kept & (vt[rows] == 2))

            def side(px, py, qx, qy, rx, ry):
                return (qx - px) * (ry - py) - (qy - py) * (rx - px)

            d1 = side(ax[a][:, None], ay[a][:, None], bx[a][:, None], by[a][:, None], ax[v][None, :], ay[v][None, :])
            d2 = side(ax[a][:, None], ay[a][:, None], bx[a][:, None], by[a][:, None], bx[v][None, :], by[v][None, :])
            d3 = side(ax[v][None, :], ay[v][None, :], bx[v][None, :], by[v][None, :], ax[a][:, None], ay[a][:, None])
            d4 = side(ax[v][None, :], ay[v][None, :], bx[v][None, :], by[v][None, :], bx[a][:, None], by[a][:, None])
            cell[f"kept_mm_per_mm2_{cut:.0f}"] = float(length[kept].sum() / 9.0)
            cell[f"crossings_{cut:.0f}"] = int(((d1 * d2 < 0) & (d3 * d4 < 0)).sum())
        out[eye][mode] = cell
    print(eye, out[eye], flush=True)
for key in ("kept_mm_per_mm2_15", "crossings_15", "kept_mm_per_mm2_20", "crossings_20"):
    a = np.array([out[e]["base"][key] for e in MACULA_EYES], float)
    b = np.array([out[e]["best"][key] for e in MACULA_EYES], float)
    d = b - a
    print(f"{key}: unchanged {a.mean():.2f} (SD {a.std(ddof=1):.2f}), best {b.mean():.2f} (SD {b.std(ddof=1):.2f}), difference {d.mean():+.2f} (SD {d.std(ddof=1):.2f}), falls {(d < 0).sum()}, rises {(d > 0).sum()}, least best {b.min():.2f}")
    out[key] = dict(base=a.mean(), base_sd=a.std(ddof=1), best=b.mean(), best_sd=b.std(ddof=1), diff=d.mean(), diff_sd=d.std(ddof=1), falls=int((d < 0).sum()), rises=int((d > 0).sum()), best_min=float(b.min()), base_min=float(a.min()), per_eye_best=b.tolist(), per_eye_base=a.tolist())
(WORK / "labels.json").write_text(json.dumps(out, indent=1, default=float))
