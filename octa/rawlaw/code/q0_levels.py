"""What the noise-corrected complex decorrelation (stage 1, box 3 x 3, 3 pairs, both channels) reads by region:
the avascular core (static by anatomy), the inner slab elsewhere, the lumen of wide vessels, the outer nuclear
layer and the ellipsoid band inside and outside the core. From the compact volumes only.
    python -I q0_levels.py VOLDIR MAPS.npz VESSELS.npz OUT.json
"""
import sys, json
import numpy as np
from scipy.ndimage import binary_erosion

voldir, maps, vessels, out = sys.argv[1:5]
cd = np.load(f"{voldir}/cd.npy", mmap_mode="r"); s1 = np.load(f"{voldir}/s1.npy", mmap_mode="r"); s0 = np.load(f"{voldir}/s0.npy", mmap_mode="r")
st = np.load(f"{voldir}/stage1.npz"); noise = st["noise"]
mp = np.load(maps); ilm, ez = mp["ilm"], mp["rpe"]
vs = np.load(vessels); wide, dist_out, faz, r_um = vs["wide"], vs["dist_out"], vs["faz"], vs["r_um"]
core = binary_erosion(wide, structure=np.ones((1, 3), bool))
z = np.arange(300)[None, None, :]
rel = (z - ilm[:, :, None]) / np.maximum((ez - ilm)[:, :, None], 1)
c = cd[...].astype(np.float32) / 255 * 1.5; valid = cd[...] > 0
snr1 = 10 ** ((s1[...].astype(np.float32) / 4 + 60) / 10) / noise[:, 1][:, None, None] - 1
res = {}
bands = [("0.05-0.20", 0.05, 0.20), ("0.20-0.36", 0.20, 0.36), ("0.36-0.52", 0.36, 0.52), ("0.52-0.68", 0.52, 0.68), ("0.74-0.93 (outer nuclear)", 0.74, 0.93), ("1.00-1.12 (ellipsoid band)", 1.0, 1.12)]
regions = {"avascular core": faz[:, :, None], "outside, 25 um from wide vessels, 260 um from the centre": ((dist_out >= 25) & (r_um > 260))[:, :, None], "wide vessel, eroded": core[:, :, None]}
print(f"{'region':60s} {'depth':28s} {'n valid':>9s} {'valid':>6s} {'SNR dB':>7s} {'mean':>6s} {'p10':>6s} {'p50':>6s} {'p90':>6s} {'>0.45':>6s} {'<0.2':>6s}")
for rn, rm in regions.items():
    for bn, lo, hi in bands:
        m = rm & (rel >= lo) & (rel < hi)
        mv = m & valid
        v = c[mv]
        if len(v) < 100:
            continue
        row = {"n": int(len(v)), "valid_share": round(float(mv.sum() / m.sum()), 3), "snr_db_ch1": round(float(10 * np.log10(max(snr1[m].mean(), 1e-3))), 1), "mean": round(float(v.mean()), 3),
               "p10": round(float(np.percentile(v, 10)), 3), "p50": round(float(np.percentile(v, 50)), 3), "p90": round(float(np.percentile(v, 90)), 3),
               "share_above_0.45": round(float((v > 0.45).mean()), 3), "share_below_0.2": round(float((v < 0.2).mean()), 3)}
        res[f"{rn} | {bn}"] = row
        print(f"{rn:60s} {bn:28s} {row['n']:9d} {row['valid_share']:6.2f} {row['snr_db_ch1']:7.1f} {row['mean']:6.3f} {row['p10']:6.3f} {row['p50']:6.3f} {row['p90']:6.3f} {row['share_above_0.45']:6.3f} {row['share_below_0.2']:6.3f}")
json.dump(res, open(out, "w"), indent=1)
