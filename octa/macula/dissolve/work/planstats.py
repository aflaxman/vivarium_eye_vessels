"""Statistics of the drawn table of an eye for several parameter sets (no field is built)."""
import sys, json, time
import numpy as np
import dissolve
from grow import grown
import layers as L

seed = int(sys.argv[1])
state, table = grown(seed)
traits = L.eye_traits(seed, state["anat"])
eye = table.attrs["anat"]["eye"]
x0, y0, par0, rad0, vt0, fl0 = (table[k].to_numpy() for k in ("x", "y", "parent", "radius", "vtype", "flow"))

def stats(params):
    t = time.time()
    d = dissolve.apply(table, traits, params)
    x, y, par, rad, vt, st = (d[k].to_numpy() for k in ("x", "y", "parent", "radius", "vtype", "stem"))
    trait = np.where(vt == 2, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
    avg = 2000 * rad / trait
    has = par >= 0
    L_ = np.zeros(len(x)); L_[has] = np.hypot(x[has] - x[par[has]], y[has] - y[par[has]])
    mx, my = np.where(has, 0.5 * (x + x[np.maximum(par, 0)]), x), np.where(has, 0.5 * (y + y[np.maximum(par, 0)]), y)
    r = np.hypot(mx, my)
    ring = has & (r >= 0.5) & (r <= 1.4)
    area = np.pi * (1.4**2 - 0.5**2)
    f3 = has & (np.abs(mx) <= 1.5) & (np.abs(my) <= 1.5)
    children = np.bincount(par[has], minlength=len(x))
    tips = (children == 0) & has
    out = dict(params=params, seconds=round(time.time() - t, 1), info=d.attrs["dissolve"])
    out["ring: drawn mm/mm2 by avg lumen <12,12-15,15-20,20-25,25+"] = [round(float(L_[ring & (avg >= lo) & (avg < hi)].sum() / area), 2) for lo, hi in ((0, 12), (12, 15), (15, 20), (20, 25), (25, 1e9))]
    out["ring: stems mm/mm2 (all, >=15 um)"] = [round(float(L_[ring & st].sum() / area), 2), round(float(L_[ring & st & (avg >= 15)].sum() / area), 2)]
    out["3 mm field: drawn >=15 um mm/mm2"] = round(float(L_[f3 & (avg >= 15)].sum() / 9), 2)
    out["3 mm field: drawn mm/mm2"] = round(float(L_[f3].sum() / 9), 2)
    out["ring: tips per mm2 (art, ven)"] = [round(float((tips & ring & (vt == k)).sum() / area), 1) for k in (1, 2)]
    begins = st & has & ~st[np.maximum(par, 0)]
    out["ring: stems per mm2 (art, ven)"] = [round(float((begins & ring & (vt == k)).sum() / area), 1) for k in (1, 2)]
    # length of a stem: from its begin to each tip, path length
    path = np.zeros(len(x))
    for k in np.flatnonzero(st):  # stem nodes are appended parents first
        path[k] = (path[par[k]] if st[par[k]] else 0.0) + L_[k]
    tl = path[tips & st & ring]
    out["ring: length of a stem to its tip um (median, p90, max)"] = [round(float(1e3 * np.median(tl))), round(float(1e3 * np.percentile(tl, 90))), round(float(1e3 * tl.max()))] if len(tl) else None
    out["ring: lumen at tips um (median)"] = round(float(np.median(avg[tips & st & ring])), 1) if len(tl) else None
    # crossing counts of circle 1.2 mm by lumen
    r_a, r_b = np.hypot(x, y), np.hypot(x[np.maximum(par, 0)], y[np.maximum(par, 0)])
    cross = has & ((r_a - 1.2) * (r_b - 1.2) < 0)
    out["across the 1.2 mm circle: all, >=15, >=20, >=25"] = [int((cross & (avg >= c)).sum()) for c in (0, 15, 20, 25)]
    return out

sets = [json.loads(a) for a in sys.argv[2:]] or [dict()]
for params in sets:
    print(json.dumps(stats(params)))
