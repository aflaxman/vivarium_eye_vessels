"""Do the vessels that a fundus photograph shows keep their courses and their lumens under a variant?

    py.sh code/kept_courses.py BASE VARIANT [--seeds 6001,6002]   -> work/kept_courses__VARIANT.json (and printed)

Read from the kept node tables (work/nodes/NAME/eye<seed>.pkl). A channel is the pair (tissue site, the tissue
site through which it is perfused), read from the rows of the node table that lie on tissue sites. For the
channels of the unchanged eye that a photograph shows (flow of 0.485 mm2 and more, the twig anchor), by distance
of the site from the fovea: the share that the variant has as the same channel (same site, same parent site,
same system); the share that it still shows (0.485 mm2 and more); the ratio of the lumen (variant over
unchanged) of those; and the length of vessel of 0.485 mm2 and more that only one of the two eyes has.
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
VISIBLE = 0.485
ZONES = (("within 1.5 mm", 0.0, 1.5), ("1.5 to 2.4 mm", 1.5, 2.4), ("2.4 to 4 mm", 2.4, 4.0), ("beyond 4 mm", 4.0, 1e9))


def channels(nodes) -> dict:
    """site -> (parent site, flow, lumen um, x, y, length of the channel) for both systems, keyed (vtype, site)."""
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    par = nodes["parent"].to_numpy().astype(int)
    site = nodes["site"].to_numpy().astype(int)
    vt = nodes["vtype"].to_numpy().astype(int)
    flow = nodes["flow"].to_numpy(float)
    lum = 2000.0 * nodes["radius"].to_numpy(float)
    out = {}
    for i in np.nonzero((site >= 0) & (par >= 0))[0]:
        j, length = par[i], float(np.hypot(x[i] - x[par[i]], y[i] - y[par[i]]))
        while j >= 0 and site[j] < 0:
            if par[j] < 0:
                break
            length += float(np.hypot(x[j] - x[par[j]], y[j] - y[par[j]]))
            j = par[j]
        if j >= 0 and site[j] >= 0:
            out[(int(vt[i]), int(site[i]))] = (int(site[j]), float(flow[i]), float(lum[i]), float(x[i]), float(y[i]), length)
    return out


def compare(base, variant) -> dict:
    a, b = channels(base), channels(variant)
    res = {}
    for name, lo, hi in ZONES:
        keys = [k for k, v in a.items() if v[1] >= VISIBLE and lo <= np.hypot(v[3], v[4]) < hi]
        same = [k for k in keys if k in b and b[k][0] == a[k][0]]
        shown = [k for k in same if b[k][1] >= VISIBLE]
        ratio = np.array([b[k][2] / a[k][2] for k in shown]) if shown else np.array([np.nan])
        ratio_all = np.array([b[k][2] / a[k][2] for k in same]) if same else np.array([np.nan])
        new = [k for k, v in b.items() if v[1] >= VISIBLE and lo <= np.hypot(v[3], v[4]) < hi and not (k in a and a[k][1] >= VISIBLE)]
        lost = [k for k in keys if not (k in b and b[k][1] >= VISIBLE)]
        res[name] = dict(
            visible_channels=len(keys),
            visible_length_mm=float(sum(a[k][5] for k in keys)),
            share_same_channel=len(same) / max(len(keys), 1),
            share_still_visible=len(shown) / max(len(keys), 1),
            lumen_ratio_median=float(np.nanmedian(ratio)),
            lumen_ratio_p5=float(np.nanpercentile(ratio, 5)),
            lumen_ratio_p95=float(np.nanpercentile(ratio, 95)),
            share_lumen_within_1_percent=float(np.mean(np.abs(ratio_all - 1.0) <= 0.01)) if same else float("nan"),
            share_lumen_identical=float(np.mean(ratio_all == 1.0)) if same else float("nan"),
            new_visible_length_mm=float(sum(b[k][5] for k in new)),
            lost_visible_length_mm=float(sum(a[k][5] for k in lost)),
        )
    return res


def main() -> None:
    base_name, name = sys.argv[1], sys.argv[2]
    seeds = list(range(6001, 6009))
    if "--seeds" in sys.argv:
        seeds = [int(s) for s in sys.argv[sys.argv.index("--seeds") + 1].split(",")]
    per_eye = {}
    for seed in seeds:
        tables = []
        for n in (base_name, name):
            with open(HERE / "work" / "nodes" / n / f"eye{seed}.pkl", "rb") as handle:
                tables.append(pickle.load(handle)[1])
        per_eye[str(seed)] = compare(*tables)
    out = {"base": base_name, "variant": name, "per_eye": per_eye, "mean": {}}
    for zone, _, _ in ZONES:
        out["mean"][zone] = {k: float(np.nanmean([per_eye[s][zone][k] for s in per_eye])) for k in per_eye[str(seeds[0])][zone]}
    (HERE / "work" / f"kept_courses__{name}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"{name} against {base_name}, means of {len(seeds)} eyes; channels of 0.485 mm2 and more of the unchanged eye")
    print("| distance from the fovea | such channels (mm) | same channel in the variant | still 0.485 mm2 and more | lumen ratio of those: median (5th to 95th percentile) | lumen identical | within 1 % | vessel of that size only the variant has (mm) | only the unchanged eye has (mm) |")
    print("|---|---|---|---|---|---|---|---|---|")
    for zone, _, _ in ZONES:
        m = out["mean"][zone]
        print(f"| {zone} | {m['visible_channels']:.0f} ({m['visible_length_mm']:.1f}) | {m['share_same_channel']:.4f} | {m['share_still_visible']:.4f} | {m['lumen_ratio_median']:.4f} ({m['lumen_ratio_p5']:.3f} to {m['lumen_ratio_p95']:.3f}) | {m['share_lumen_identical']:.3f} | {m['share_lumen_within_1_percent']:.3f} | {m['new_visible_length_mm']:.2f} | {m['lost_visible_length_mm']:.2f} |")


if __name__ == "__main__":
    main()
