"""The blood of the bed by the prototype's own solve (a network built with flow=True): mine, the builder's.

    bedflow.py PREFIX OUT.json
Speed is the table's (mean over the lumen, mm/s), by length of the pieces whose middle lies in the field proper: mean,
SD over mean, share of the length below a tenth of the mean and below 0.1 mm/s, for the bed (pieces along the fibres and
across them apart), its links, and the superficial bed in the same region (where the bed of the nerve fibre layer is:
beyond 0.75 mm from the fovea). And along the parts of the bed between two links: the pressure the bed has across a
link, and what pressures the superficial bed offers within the reach of a link (0.12 mm) of every foot of a link: the
room a rule of the links by pressure would have."""
import json, sys
import numpy as np
from scipy.spatial import cKDTree
import interchange as ix
import nfl as NF
from beds import PARAMS

prefix, out = sys.argv[1], sys.argv[2]
nodes, seg, meta = ix.load(prefix)
(cx, cy), side = meta["field"]["centre"], meta["field"]["side"]
half = side / 2
x, y, z, pr = (nodes[k].to_numpy() for k in ("x", "y", "depth", "pressure"))
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
role, bed, kind, rad, speed, flow = (seg[k].to_numpy() for k in ("role", "bed", "kind", "radius", "speed", "flow"))
names = meta.get("roles", [])
link = np.isin(role, [i for i, n in enumerate(names) if "nerve fibre bed and the superficial" in n])
length = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
inf = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
model = NF.Model(meta["traits"], PARAMS["nfl"])
ex, ey = model.fibre(mx, my)
flat = np.maximum(np.hypot(x[b] - x[a], y[b] - y[a]), 1e-12)
ang = np.degrees(np.arccos(np.clip(np.abs((x[b] - x[a]) * ex + (y[b] - y[a]) * ey) / flat, 0, 1)))
bed0 = (bed == 0) & (role != 0)


def row(mask):
    m = mask & inf
    solved = m & np.isfinite(speed)
    v, L = np.abs(speed[solved]), length[solved]
    if L.sum() <= 0:
        return dict(length_mm=float(length[m].sum()), solved_share=0.0)
    mean = float(np.average(v, weights=L))
    order = np.argsort(v)
    cum = np.cumsum(L[order]) / L.sum()
    return dict(length_mm=round(float(length[m].sum()), 2), solved_share_of_length=round(float(L.sum() / max(length[m].sum(), 1e-12)), 4), speed_mean_mm_s=round(mean, 4),
                speed_median_mm_s=round(float(v[order][np.searchsorted(cum, 0.5)]), 4), sd_over_mean=round(float(np.sqrt(np.average((v - mean) ** 2, weights=L)) / mean), 3),
                share_of_length_below_a_tenth_of_the_mean=round(float(L[v < 0.1 * mean].sum() / L.sum()), 4), share_of_length_below_a_tenth_of_the_mean_of_the_superficial_bed=None,
                share_of_length_below_0_1_mm_s=round(float(L[v < 0.1].sum() / L.sum()), 4), flow_pl_s_mean=round(float(np.average(1e6 * np.abs(flow[solved]), weights=L)), 3))


far = np.hypot(mx, my) >= 0.75
res = dict(prefix=prefix, seed=meta["seed"], what="speed of the table (mean over the lumen), by length, field proper",
           rows={"bed of the nerve fibre layer": row(bed0), "of it along the fibres (within 45 degrees)": row(bed0 & (ang < 45)), "of it across (joins)": row(bed0 & (ang >= 45)),
                 "links": row(link), "superficial bed, capillaries, beyond 0.75 mm from the fovea": row((bed == 1) & (kind == 3) & (role != 0) & far),
                 "superficial bed, capillaries, whole field": row((bed == 1) & (kind == 3) & (role != 0))})
ref = res["rows"]["superficial bed, capillaries, beyond 0.75 mm from the fovea"].get("speed_mean_mm_s")
for k, r in res["rows"].items():
    mask = {"bed of the nerve fibre layer": bed0, "of it along the fibres (within 45 degrees)": bed0 & (ang < 45), "of it across (joins)": bed0 & (ang >= 45), "links": link}.get(k)
    if mask is not None and ref:
        s = mask & inf & np.isfinite(speed)
        r["share_of_length_below_a_tenth_of_the_mean_of_the_superficial_bed"] = round(float(length[s & (np.abs(speed) < 0.1 * ref)].sum() / max(length[s].sum(), 1e-12)), 4)
# the feet of the links: pressure at the foot against what the superficial bed offers within 0.12 mm of it
on_bed = np.zeros(len(x), bool)
on_bed[a[bed0]] = True
on_bed[b[bed0]] = True
lk = np.flatnonzero(link)
foot = np.unique(np.r_[a[lk][on_bed[a[lk]]], b[lk][on_bed[b[lk]]]])
foot = foot[(np.abs(x[foot] - cx) <= half) & (np.abs(y[foot] - cy) <= half) & np.isfinite(pr[foot])]
s1 = np.flatnonzero((bed == 1) & (kind == 3) & (role != 0))
n1 = np.unique(np.r_[a[s1], b[s1]])
n1 = n1[np.isfinite(pr[n1])]
found = cKDTree(np.column_stack([x[n1], y[n1]])).query_ball_point(np.column_stack([x[foot], y[foot]]), 0.12)
lo = np.array([pr[n1[f]].min() if len(f) else np.nan for f in found])
hi = np.array([pr[n1[f]].max() if len(f) else np.nan for f in found])
ok = np.isfinite(lo)
res["pressure"] = dict(feet_of_links_in_the_field=int(len(foot)), pressure_at_the_feet_mmHg_mean=round(float(pr[foot].mean()), 2), sd_between_feet_mmHg=round(float(pr[foot].std()), 2),
                       range_the_superficial_bed_offers_within_0_12_mm_of_a_foot_mmHg_mean=round(float((hi - lo)[ok].mean()), 2), median=round(float(np.median((hi - lo)[ok])), 2))
# pressure difference between the two ends of every piece of the bed, per mm: what drives it
dp = np.abs(pr[a] - pr[b]) / np.maximum(length, 1e-9)
m = bed0 & inf & np.isfinite(dp)
m1 = (bed == 1) & (kind == 3) & (role != 0) & inf & far & np.isfinite(dp)
res["pressure"]["gradient_along_the_bed_mmHg_per_mm_mean"] = round(float(np.average(dp[m], weights=length[m])), 2)
res["pressure"]["gradient_along_the_superficial_bed_mmHg_per_mm_mean (beyond 0.75 mm)"] = round(float(np.average(dp[m1], weights=length[m1])), 2)
json.dump(res, open(out, "w"), indent=1)
for k, r in res["rows"].items():
    print(f"{k[:58]:58s}", {kk: vv for kk, vv in r.items() if kk not in ("length_mm",)})
print(res["pressure"])
