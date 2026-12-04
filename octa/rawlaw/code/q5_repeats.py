"""Q5: from repeat to repeat. (1) En face values of single pairs: how much a wide-vessel pixel and a capillary pixel
change between two pairs of one place that share no scan. (2) How much of the variation of the en face picture of
one pair follows the scan line (place). (3) Lines lifted by bulk motion. From the compact volumes; the pixels are
chosen from the rows before and after (stage 3 and the neighbour en face picture).
    python -I q5_repeats.py VOLDIR MAPS.npz VESSELS.npz OUT.json
"""
import sys, json
import numpy as np
from scipy.ndimage import uniform_filter
import octlib as o

voldir, maps, vessels, out = sys.argv[1:5]
L = lambda n: np.load(f"{voldir}/{n}.npy", mmap_mode="r")
mp = np.load(maps); ilm, ez = mp["ilm"], mp["rpe"]
vs = np.load(vessels); wide, ridge, calibre, dist_out, faz, r_um, En = vs["wide"], vs["ridge"], vs["calibre"], vs["dist_out"], vs["faz"], vs["r_um"], vs["en_neighbour"]
st = np.load(f"{voldir}/stage1.npz"); noise = st["noise"]
NP, NX, NZ = L("s1").shape
z = np.arange(NZ)[None, None, :]
rel = (z - ilm[:, :, None]) / np.maximum((ez - ilm)[:, :, None], 1)
slab = (rel >= 0.02) & (rel < 0.68)
snr = 10 ** ((L("s1")[...].astype(np.float32) / 4 + 60) / 10) / noise[:, 1][:, None, None] - 1
ok = slab & (snr > 2.0)                                     # voxels under 3 dB are left out of every projection
res = {}
proj = {}
for p in range(3):
    d4 = (L(f"d4_{p}")[...].astype(np.float32) / 255) ** 2
    d1 = o.d_from_u(L(f"u1_{p}")[...].astype(np.float32) / 255)
    for name, v in (("d4", d4), ("d1", d1)):
        proj[(name, "max", p)] = np.where(ok, v, 0).max(axis=2)
        proj[(name, "mean", p)] = (v * ok).sum(axis=2) / np.maximum(ok.sum(axis=2), 1)
        vs3 = uniform_filter(v, (1, 3, 3), mode="nearest")
        proj[(name, "max of 3x3 box", p)] = np.where(ok, vs3, 0).max(axis=2)
    del d4, d1
# pixels: wide-vessel axis (calibre >= 30 um); capillary pixels = the brightest fifth of the neighbour en face picture
# among pixels 25 um or more from wide vessels and 260 um from the centre; "between" = the dimmest fifth there
region = (dist_out >= 25) & (r_um > 260); region[[0, -1]] = False
hi, lo = np.percentile(En[region], 80), np.percentile(En[region], 20)
classes = {"wide vessel axis (>= 30 um)": ridge & (calibre >= 30), "wide vessel (mask)": wide & (calibre >= 30), "capillary pixels (brightest fifth of the neighbour picture)": region & (En >= hi),
           "between capillaries (dimmest fifth)": region & (En <= lo), "avascular core": faz}
print("pixels:", {k: int(v.sum()) for k, v in classes.items()})
print("\nchange between the pairs (0,1) and (2,3) of a place, per en face pixel: mean level; CV between pairs = sqrt(mean (a - b)^2 / 2) / mean")
R = {}
for (name, how) in (("d4", "max"), ("d4", "max of 3x3 box"), ("d4", "mean"), ("d1", "max"), ("d1", "max of 3x3 box"), ("d1", "mean")):
    a, b, c = proj[(name, how, 0)], proj[(name, how, 2)], proj[(name, how, 1)]
    row = {}
    for cn, m in classes.items():
        mean = 0.5 * (a[m].mean() + b[m].mean())
        row[cn] = {"mean": round(float(mean), 4), "cv_between_pairs": round(float(np.sqrt(0.5 * ((a[m] - b[m]) ** 2).mean()) / mean), 4),
                   "sd_between_pairs": round(float(np.sqrt(0.5 * ((a[m] - b[m]) ** 2).mean())), 4)}
    cap, wv = row["capillary pixels (brightest fifth of the neighbour picture)"], row["wide vessel axis (>= 30 um)"]
    row["ratio_capillary_over_wide_axis"] = round(cap["cv_between_pairs"] / wv["cv_between_pairs"], 2)
    # the same with the floor (the level between capillaries) taken off both, as a display does
    floor = row["between capillaries (dimmest fifth)"]["mean"]
    row["ratio_with_the_floor_between_capillaries_taken_off"] = round((cap["sd_between_pairs"] / max(cap["mean"] - floor, 1e-6)) / (wv["sd_between_pairs"] / max(wv["mean"] - floor, 1e-6)), 2)
    R[f"{name}, {how} over the inner slab"] = row
    print(f"  {name}, {how}: " + "; ".join(f"{k.split(' (')[0]} {v['mean']:.3f} / {v['cv_between_pairs']:.3f}" for k, v in row.items() if isinstance(v, dict)) +
          f"  -> ratio capillary : wide axis {row['ratio_capillary_over_wide_axis']}, with the floor taken off {row['ratio_with_the_floor_between_capillaries_taken_off']}")
res["between_pairs"] = R

# how much follows the scan line: for the picture of one pair, share of the variance over pixels of a class that is a
# shift of the whole line (variance of the line means, less what the scatter within lines makes of it)
print("\nshare of the variance of the en face picture of ONE pair that is a shift of whole scan lines")
LN = {}
for (name, how) in (("d4", "max"), ("d4", "mean"), ("d1", "max")):
    row = {}
    for cn in ("capillary pixels (brightest fifth of the neighbour picture)", "between capillaries (dimmest fifth)", "wide vessel (mask)"):
        m = classes[cn]; shares = []
        for p in range(3):
            v = proj[(name, how, p)]
            rows_ = [v[y][m[y]] for y in range(NP) if m[y].sum() >= 12]
            allv = np.concatenate(rows_); tot = allv.var()
            means = np.array([r.mean() for r in rows_]); within = np.mean([r.var(ddof=1) / len(r) for r in rows_])
            shares.append(max(means.var() - within, 0) / tot)
        row[cn] = round(float(np.mean(shares)), 3)
    LN[f"{name}, {how}"] = row; print(f"  {name}, {how}: {row}")
res["share_of_variance_along_scan_lines"] = LN
# lines lifted as a whole: level of the static bright band (ellipsoid zone, rel 1.0 to 1.12, SNR > 100) per place and pair
band = (rel >= 1.0) & (rel <= 1.12) & (snr > 100) & (dist_out >= 25)[:, :, None]
lev = np.zeros((NP, 3)); lev1 = np.zeros((NP, 3))
for p in range(3):
    d4 = (L(f"d4_{p}")[...].astype(np.float32) / 255) ** 2; d1 = o.d_from_u(L(f"u1_{p}")[...].astype(np.float32) / 255)
    lev[:, p] = (d4 * band).sum(axis=(1, 2)) / np.maximum(band.sum(axis=(1, 2)), 1); lev1[:, p] = (d1 * band).sum(axis=(1, 2)) / np.maximum(band.sum(axis=(1, 2)), 1)
med, mad = np.median(lev), np.median(np.abs(lev - np.median(lev))) * 1.4826
lifted = lev > med + 4 * mad
sh = st["shifts"]; dz = np.concatenate([sh[:, :1, 0], np.diff(sh[:, :, 0], axis=1)], axis=1); dx = np.concatenate([sh[:, :1, 2], np.diff(sh[:, :, 2], axis=1)], axis=1)
res["static_band_level_per_pair_d4"] = {"median": round(float(med), 4), "robust_sd": round(float(mad), 4), "p95": round(float(np.percentile(lev, 95)), 4), "max": round(float(lev.max()), 4),
                                         "pairs_lifted_by_more_than_4_sd": int(lifted.sum()), "of_pairs": int(lev.size), "places_with_a_lifted_pair": int(lifted.any(axis=1).sum()),
                                         "corr_with_abs_axial_step": round(float(np.corrcoef(np.abs(dz).ravel(), lev.ravel())[0, 1]), 3), "corr_with_abs_lateral_step": round(float(np.corrcoef(np.abs(dx).ravel(), lev.ravel())[0, 1]), 3),
                                         "mean_level_of_lifted_pairs": round(float(lev[lifted].mean()), 4) if lifted.any() else None,
                                         "share_of_lifted_pairs_with_lateral_step_over_0.3_alines": round(float((np.abs(dx)[lifted] > 0.3).mean()), 3) if lifted.any() else None,
                                         "share_of_all_pairs_with_lateral_step_over_0.3_alines": round(float((np.abs(dx) > 0.3).mean()), 3)}
print("\nlevel of the static bright band per pair (D4):", res["static_band_level_per_pair_d4"])
res["axial_step_um_between_repeats"] = {"median_abs": round(float(np.median(np.abs(dz)) * 1.74), 2), "p90_abs": round(float(np.percentile(np.abs(dz), 90) * 1.74), 2), "max_abs": round(float(np.abs(dz).max() * 1.74), 2)}
res["lateral_step_um_between_repeats"] = {"median_abs": round(float(np.median(np.abs(dx)) * 5.35), 2), "p90_abs": round(float(np.percentile(np.abs(dx), 90) * 5.35), 2), "max_abs": round(float(np.abs(dx).max() * 5.35), 2)}
print("axial step between repeats, um:", res["axial_step_um_between_repeats"], "; lateral, um:", res["lateral_step_um_between_repeats"])
np.savez(out.replace(".json", "_enface.npz"), **{f"{n}_{h.replace(' ', '_')}_{p}": v.astype(np.float32) for (n, h, p), v in proj.items() if h != "max of 3x3 box"}, static_level=lev)
json.dump(res, open(out, "w"), indent=1)
