"""Q5 again: the change of an en face value between two pairs of a place that share no scan, for wide-vessel,
capillary and in-between pixels; the share of the scan line in the variance of a picture of one pair; lines lifted
as a whole. Classes of pixels from the rows before and after (never from the place itself).
Planted first: two pictures with known levels and known change; a picture with a known share of line shifts.
    python -I vq7.py OUTDIR OUT.json
"""
import json, sys
import numpy as np
from scipy import ndimage as ndi
import vlib as v
out, out_json = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(23)
res = {}

def between(a, b):
    """level, SD of the change between two independent pictures (root of half the mean squared difference), CV."""
    lev = float(0.5 * (a.mean() + b.mean())); sd = float(np.sqrt(0.5 * ((a - b) ** 2).mean()))
    return lev, sd, sd / lev

def line_share(img, cls):
    """Share of the variance over the pixels of a class that is a shift of whole lines (places): one-way analysis of variance."""
    ms_w_num = ms_w_den = 0.0; means, ns = [], []
    for y in range(img.shape[0]):
        x = img[y][cls[y]]
        if x.size >= 5:
            means.append(x.mean()); ns.append(x.size); ms_w_num += ((x - x.mean()) ** 2).sum(); ms_w_den += x.size - 1
    means, ns = np.array(means), np.array(ns)
    msw = ms_w_num / ms_w_den
    grand = (means * ns).sum() / ns.sum()
    var_line = max(0.0, float(((means - grand) ** 2 * ns).sum() / ns.sum() - msw * (len(ns) - 1) / ns.sum()))
    return float(var_line / (var_line + msw))

# ---- planted
shape = (240, 448)
truth = np.full(shape, 0.326); clsA = np.zeros(shape, bool); clsB = np.zeros(shape, bool)
clsA[:, 50:60] = True; clsB[:, 200:300] = True; truth[clsA] = 0.46; truth[clsB] = 0.38
sdmap = np.full(shape, 0.08); sdmap[clsA] = 0.090; sdmap[clsB] = 0.083
a, b = truth + sdmap * rng.standard_normal(shape), truth + sdmap * rng.standard_normal(shape)
la, sa, ca = between(a[clsA], b[clsA]); lb, sb, cb = between(a[clsB], b[clsB])
fl = 0.5 * (a[~clsA & ~clsB].mean() + b[~clsA & ~clsB].mean())
res["planted"] = {"cv_A": [round(ca, 3), round(0.090 / 0.46, 3)], "cv_B": [round(cb, 3), round(0.083 / 0.38, 3)], "ratio_from_floor": [round(float((sb / (lb - fl)) / (sa / (la - fl))), 2), round((0.083 / 0.054) / (0.090 / 0.134), 2)]}
img = 0.3 + 0.08 * rng.standard_normal(shape) + (0.08 * np.sqrt(0.05 / 0.95)) * rng.standard_normal((240, 1))
res["planted"]["line_share"] = [round(line_share(img, clsB), 3), 0.05]
print("planted (returned, planted):", res["planted"])
assert abs(res["planted"]["line_share"][0] - 0.05) < 0.015 and abs(res["planted"]["ratio_from_floor"][0] - res["planted"]["ratio_from_floor"][1]) < 0.25

# ---- the volume
e = np.load(out + "/enface_pairs.npz"); sel = np.load(out + "/sel.npz")
cw, cridge, ccal, r_um, foot = sel["col_wide"], sel["col_ridge"], sel["col_calibre"], sel["r_um"], sel["foot"]
far = ndi.distance_transform_edt(~(cw | foot), sampling=(v.UM_Y, v.UM_X))
m3 = e["mean4"].mean(axis=0)
m3 = m3 - np.median(m3, axis=1, keepdims=True) + np.median(m3)
nbp = m3.copy(); nbp[1:-1] = 0.5 * (m3[:-2] + m3[2:]); nbp[0] = m3[1]; nbp[-1] = m3[-2]
nbp = ndi.uniform_filter(nbp, (1, 3), mode="nearest")
region = (far > 25) & (r_um > 260)
q20, q80 = np.percentile(nbp[region], [20, 80])
classes = {"wide axis (the colleague's ridge, 30 um and more)": cridge & (ccal >= 30), "capillary pixels (brightest fifth of the neighbour picture)": region & (nbp >= q80),
           "between (dimmest fifth)": region & (nbp <= q20), "avascular core": (r_um <= 150) & ~foot & ~cw}
print({k: int(val.sum()) for k, val in classes.items()})
res["pixels"] = {k: int(val.sum()) for k, val in classes.items()}
res["projections"] = {}
for name, arr, ib in (("largest, 4 bands", e["max4"], 2), ("mean, 4 bands", e["mean4"], 2), ("largest, full spectrum", e["max1"], 1), ("mean, full spectrum", e["mean1"], 1)):
    a, b = arr[0], arr[ib]
    row = {}
    for cname, cls in classes.items():
        lev, sd, cvv = between(a[cls], b[cls])
        row[cname] = {"level": round(lev, 4), "sd_between_pairs": round(sd, 4), "cv_between_pairs": round(cvv, 4), "line_share_one_pair": round(line_share(a, cls), 3)}
    k_w, k_c, k_b = list(classes)[:3]
    floor = row[k_b]["level"]
    row["ratio_capillary_to_wide"] = round(row[k_c]["cv_between_pairs"] / row[k_w]["cv_between_pairs"], 2)
    row["ratio_counted_from_the_level_between"] = round((row[k_c]["sd_between_pairs"] / (row[k_c]["level"] - floor)) / (row[k_w]["sd_between_pairs"] / (row[k_w]["level"] - floor)), 2)
    res["projections"][name] = row
    print(f"{name}: wide {row[k_w]['level']} / {row[k_w]['cv_between_pairs']}; capillary {row[k_c]['level']} / {row[k_c]['cv_between_pairs']}; between {row[k_b]['level']} / {row[k_b]['cv_between_pairs']}; ratio {row['ratio_capillary_to_wide']}; from the floor {row['ratio_counted_from_the_level_between']}; SD wide {row[k_w]['sd_between_pairs']}, capillary {row[k_c]['sd_between_pairs']}; line share capillary {row[k_c]['line_share_one_pair']}, between {row[k_b]['line_share_one_pair']}, wide {row[k_w]['line_share_one_pair']}")
band = e["band"]; dz = e["dz"]
val = band[np.isfinite(band)]
med = float(np.median(val)); rsd = float(1.4826 * np.median(np.abs(val - med)))
lifted = band > med + 4 * rsd
step = np.abs(np.diff(dz, axis=1))
ok = np.isfinite(band)
res["lifted_lines"] = {"static_band_level_median": round(med, 4), "robust_sd": round(rsd, 4), "pairs_lifted": int(lifted.sum()), "of_pairs": int(ok.sum()), "places_with_a_lifted_pair": int(lifted.any(axis=1).sum()),
                       "mean_level_of_lifted_pairs": round(float(band[lifted].mean()), 4) if lifted.any() else None, "correlation_of_the_level_with_the_axial_step": round(float(np.corrcoef(band[ok], step[ok])[0, 1]), 3)}
print("lifted lines:", res["lifted_lines"])
json.dump(res, open(out_json, "w"), indent=1)
