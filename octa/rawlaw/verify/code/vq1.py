"""Q1 again, independently: the law of one look in the lumen of wide vessels, with classes chosen by my own rules
(vsel.py), my own estimators (vlib.py), and the variations of step 2 (a) to (c).
    python -I vq1.py OUTDIR OUT.json
"""
import json
import sys

import numpy as np
import vlib as v

out, out_json = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(7)
idx = np.load(out + "/ascans_index.npz")
sel = np.load(out + "/sel.npz")
A = np.load(out + "/ascans_wc.npy", mmap_mode="r")
ys, xs, kind = idx["y"], idx["x"], idx["kind"]
N = len(ys)
PAIRS = ((0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3))
res = {}


def looks(c: np.ndarray, layout: str, nz: int = v.NZ) -> dict:
    """c (N, 4, nz) complex of one channel -> {pair: (N, nz)} amplitude decorrelation with the band layout."""
    w = None if layout == "full" else v.band_windows(layout, nz=nz, centre=v.SPEC_CENTRE * nz / v.NZ, fwhm_amp=v.SPEC_FWHM_AMP * nz / v.NZ)
    a = v.band_amps(c, w)                                   # (M, N, 4, nz)
    return {p: v.decor(a[:, :, p[0]], a[:, :, p[1]]).astype(np.float32) for p in PAIRS}


def take(x: np.ndarray, rows_i: np.ndarray, tops: np.ndarray, offs) -> np.ndarray:
    """x (N, nz); for the A-scans rows_i with tops: the values at top + offs -> (n, len(offs))."""
    return x[rows_i[:, None], tops[:, None] + np.asarray(offs)[None, :]]


c1 = np.ascontiguousarray(A[:, 1])
c0 = np.ascontiguousarray(A[:, 0])
L = {lay: looks(c1, lay) for lay in ("full", "g4", "h4", "g11")}
amp1 = np.abs(c1)
IR = {p: v.intensity_ratio(amp1[:, p[0]], amp1[:, p[1]]).astype(np.float32) for p in PAIRS}
AR = {p: v.amplitude_ratio(amp1[:, p[0]], amp1[:, p[1]]).astype(np.float32) for p in PAIRS}
L["intensity_ratio"], L["amplitude_ratio"] = IR, AR

foot = sel["foot"][ys, xs]
top_n, len_n = sel["top_n"][ys, xs].astype(int), sel["len_n"][ys, xs].astype(int)
top_b, len_b = sel["top_b"][ys, xs].astype(int), sel["len_b"][ys, xs].astype(int)
ccal, cwide, cridge = sel["col_calibre"][ys, xs], sel["col_wide"][ys, xs], sel["col_ridge"][ys, xs]
OFF = np.arange(3, 9)                                       # rows 3 to 8 under the top: 5 to 14 um inside the lumen
classes = {
    "Wn: footprint from the tail, top from the neighbouring places": (np.nonzero((kind == 1) & foot & (top_n >= 0) & (len_n >= 10))[0], top_n),
    "Wb: footprint from the tail, top from the other pair (2,3) of the place": (np.nonzero((kind == 1) & foot & (top_b >= 0) & (len_b >= 10))[0], top_b),
    "Wn25: as Wn, and the colleague's en face calibre is 25 um or more": (np.nonzero((kind == 1) & foot & (top_n >= 0) & (len_n >= 10) & (ccal >= 25))[0], top_n),
    "Wx: as Wn but NOT in the colleague's wide mask (vessels their mask does not hold)": (np.nonzero((kind == 1) & foot & (top_n >= 0) & (len_n >= 10) & ~cwide)[0], top_n),
}
snr = (np.abs(c1) ** 2).mean(axis=1) / idx["noise"][ys, 1][:, None]


def law_row(x: np.ndarray, xa=None, xb=None) -> dict:
    d = v.describe(x)
    if xa is not None:
        d["cv_within_voxel"] = float(np.sqrt(0.5 * ((xa - xb) ** 2).mean()) / (0.5 * (xa.mean() + xb.mean())))
    f = v.law_fits(x if x.size < 400000 else rng.choice(x.ravel(), 400000, replace=False), rng)
    d["ks"] = {k: round(val["ks"], 4) for k, val in f.items()}
    d["weibull_shape"] = round(f["weibull_1"]["shape"], 3)
    d["law_shares_under_half_quarter"] = {k: [round(val["under_half"], 3), round(val["under_quarter"], 3)] for k, val in f.items() if "under_half" in val}
    return {k: (round(val, 4) if isinstance(val, float) else val) for k, val in d.items()}


print("== A. one look, one voxel, by class (looks of the pair (0,1); for Wn also (2,3), which no rule of that class has seen)")
res["A"] = {}
for cname, (ii, tops) in classes.items():
    ii = ii[tops[ii] + 40 < v.NZ]
    tp = tops[ii]
    row = {"a_scans": int(len(ii)), "voxels": int(len(ii) * len(OFF)), "signal_over_noise_dB_median": round(float(10 * np.log10(np.median(take(snr, ii, tp, OFF)))), 1)}
    for est in ("full", "g4", "h4", "g11", "intensity_ratio", "amplitude_ratio"):
        xa, xb = take(L[est][(0, 1)], ii, tp, OFF).ravel(), take(L[est][(2, 3)], ii, tp, OFF).ravel()
        pooled = np.concatenate([xa, xb]) if cname.startswith(("Wn", "Wx")) else xa
        row[est] = law_row(pooled, xa, xb)
    res["A"][cname] = row
    print(cname, f"({row['a_scans']} A-scans, {row['voxels']} voxels, {row['signal_over_noise_dB_median']} dB)")
    for est in ("full", "g4", "h4", "g11", "intensity_ratio", "amplitude_ratio"):
        r = row[est]
        print(f"   {est:16s} mean {r['mean']:.4f} CV {r['cv']:.3f} (within voxel {r['cv_within_voxel']:.3f}) skew {r['skew']:.2f} under half {r['under_half']:.3f} quarter {r['under_quarter']:.3f} | KS " + ", ".join(f"{k} {val:.3f}" for k, val in r["ks"].items()))

ii, tops = classes["Wn: footprint from the tail, top from the neighbouring places"]
ii = ii[tops[ii] + 40 < v.NZ]
tp = tops[ii]

print("== B. the choice of voxels: what a cut does (voxels of the footprint picked by the SAME look, D4 of pair (0,1) >= 0.15, against Wn)")
x_all = take(L["g4"][(0, 1)], ii, tp, OFF).ravel()
cut = x_all[x_all >= 0.15]
res["B"] = {"g4_uncut": v.describe(x_all), "g4_cut_by_the_look_itself": v.describe(cut)}
print("   uncut:", {k: round(val, 3) for k, val in res["B"]["g4_uncut"].items()}, "\n   cut:  ", {k: round(val, 3) for k, val in res["B"]["g4_cut_by_the_look_itself"].items()})
# does the law depend on where in the lumen: rows 1-2 under the top, 3-8, 9-14 (only runs of 20 rows or more)
jj = ii[len_n[ii] >= 20]
res["B"]["by_depth_in_lumen_g4"] = {}
for lab, offs in (("rows 1-2", (1, 2)), ("rows 3-8", range(3, 9)), ("rows 9-14", range(9, 15))):
    xx = np.concatenate([take(L["g4"][p], jj, tops[jj], offs).ravel() for p in ((0, 1), (2, 3))])
    xf = np.concatenate([take(L["full"][p], jj, tops[jj], offs).ravel() for p in ((0, 1), (2, 3))])
    res["B"]["by_depth_in_lumen_g4"][lab] = {"g4": v.describe(xx), "full": v.describe(xf)}
    print(f"   {lab}: g4 mean {xx.mean():.4f} CV {xx.std() / xx.mean():.3f}; full mean {xf.mean():.4f} CV {xf.std() / xf.mean():.3f}")

print("== C. pairs: correlation of two looks of a voxel, CV of the mean of pairs (class Wn)")
res["C"] = {}
for est in ("full", "g4", "g11", "intensity_ratio", "amplitude_ratio"):
    x = {p: take(L[est][p], ii, tp, OFF).ravel() for p in PAIRS}
    cc = lambda a, b: float(np.corrcoef(a, b)[0, 1])
    cvm = lambda arrs: float(np.mean(arrs, axis=0).std() / np.mean(arrs, axis=0).mean())
    row = {"cv_one_pair": cvm([x[(0, 1)]]), "corr_share_a_scan": 0.5 * (cc(x[(0, 1)], x[(1, 2)]) + cc(x[(1, 2)], x[(2, 3)])), "corr_share_none": cc(x[(0, 1)], x[(2, 3)]),
           "cv_two_sharing": cvm([x[(0, 1)], x[(1, 2)]]), "cv_two_not_sharing": cvm([x[(0, 1)], x[(2, 3)]]), "cv_three": cvm([x[(0, 1)], x[(1, 2)], x[(2, 3)]]),
           "mean_by_time_5_10_15ms": [float(np.mean([x[(0, 1)].mean(), x[(1, 2)].mean(), x[(2, 3)].mean()])), float(np.mean([x[(0, 2)].mean(), x[(1, 3)].mean()])), float(x[(0, 3)].mean())]}
    row["three_pairs_worth"] = (row["cv_one_pair"] / row["cv_three"]) ** 2
    m3 = np.mean([x[(0, 1)], x[(1, 2)], x[(2, 3)]], axis=0)
    f = v.law_fits(m3, rng)
    row["law_of_three_pair_mean_ks"] = {k: round(val["ks"], 4) for k, val in f.items()}
    res["C"][est] = {k: (round(val, 4) if isinstance(val, float) else val) for k, val in row.items()}
    print(f"   {est:16s}", res["C"][est])

print("== D. what the result hangs on (class Wn, pairs (0,1) and (2,3) pooled): channel, registration, cropping, band layout")
res["D"] = {}
def two(lk):
    xa, xb = take(lk[(0, 1)], ii, tp, OFF).ravel(), take(lk[(2, 3)], ii, tp, OFF).ravel()
    x = np.concatenate([xa, xb])
    f = v.law_fits(x, rng)
    return {"mean": round(float(x.mean()), 4), "cv": round(float(x.std() / x.mean()), 4), "under_quarter": round(float((x < 0.25 * x.mean()).mean()), 4),
            "ks_weibull_1": round(f["weibull_1"]["ks"], 4), "ks_lognormal": round(f["lognormal"]["ks"], 4), "ks_gamma": round(f["gamma"]["ks"], 4), "ks_closed_speckle": round(f["speckle_closed_unscaled"]["ks"], 4)}
variants = {"channel 1 (reference)": c1, "channel 0 (the weaker one)": c0, "both channels added coherently": c0 + c1}
dz = idx["dz"][ys]                                         # (N, 4): undo the alignment
qz = np.fft.fftfreq(v.NZ)
c1_unreg = np.fft.ifft(np.fft.fft(c1, axis=-1) * np.exp(-2j * np.pi * qz[None, None, :] * dz[:, :, None]), axis=-1).astype(np.complex64)
variants["channel 1, repeats NOT aligned along depth"] = c1_unreg
for name, c in variants.items():
    res["D"][name] = {"full": two(looks(c, "full")), "g4": two(looks(c, "g4"))}
    print(f"   {name}: full {res['D'][name]['full']}\n      g4 {res['D'][name]['g4']}")
# cropping: only rows 30..269 enter the transform (240 samples)
crop = slice(30, 270)
lk_c = looks(np.ascontiguousarray(c1[:, :, crop]), "g4", nz=240)
keep = (tp + OFF.max() < 270 - 12) & (tp + OFF.min() >= 30 + 12)
def two_crop(lk):
    xa = take(lk[(0, 1)], ii[keep], tp[keep] - 30, OFF).ravel(); xb = take(lk[(2, 3)], ii[keep], tp[keep] - 30, OFF).ravel()
    x = np.concatenate([xa, xb]); f = v.law_fits(x, rng)
    return {"mean": round(float(x.mean()), 4), "cv": round(float(x.std() / x.mean()), 4), "under_quarter": round(float((x < 0.25 * x.mean()).mean()), 4), "ks_weibull_1": round(f["weibull_1"]["ks"], 4), "ks_lognormal": round(f["lognormal"]["ks"], 4)}
res["D"]["channel 1, tomogram cropped to 240 samples before the split"] = {"g4": two_crop(lk_c)}
print("   cropped to 240 samples: g4", res["D"]["channel 1, tomogram cropped to 240 samples before the split"]["g4"])
# band layouts: CV and effective bands
res["D"]["band_layouts"] = {}
for lay in ("g2_0.5", "g3_0.3333", "h3", "g4", "h4", "g6_0.25", "g8_0.25", "g11", "g11_0.125", "h6"):
    lk = L[lay] if lay in L else looks(c1, lay)
    xa, xb = take(lk[(0, 1)], ii, tp, OFF).ravel(), take(lk[(2, 3)], ii, tp, OFF).ravel()
    x = np.concatenate([xa, xb]); f = v.law_fits(x, rng)
    cvw = float(np.sqrt(0.5 * ((xa - xb) ** 2).mean()) / x.mean())
    res["D"]["band_layouts"][lay] = {"mean": round(float(x.mean()), 4), "cv": round(float(x.std() / x.mean()), 4), "effective_bands": round((1.040 / cvw) ** 2, 2), "under_quarter": round(float((x < 0.25 * x.mean()).mean()), 4),
                                     "ks": {k: round(val["ks"], 4) for k, val in f.items() if k != "speckle_closed_unscaled"}}
    print(f"   layout {lay:10s}", res["D"]["band_layouts"][lay])

print("== E. from voxels to the model's cell: CV of box means (depth rows x A-lines), runs of 20 rows or more, rows 3..12 under the top")
pos = {(int(a), int(b)): k for k, (a, b) in enumerate(zip(ys, xs))}
res["E"] = {}
cen = [k for k in jj if (int(ys[k]), int(xs[k]) + 1) in pos and (int(ys[k]), int(xs[k]) - 1) in pos]
cen = np.array([k for k in cen if foot[pos[(int(ys[k]), int(xs[k]) + 1)]] and foot[pos[(int(ys[k]), int(xs[k]) - 1)]]])
right = np.array([pos[(int(ys[k]), int(xs[k]) + 1)] for k in cen]); left = np.array([pos[(int(ys[k]), int(xs[k]) - 1)] for k in cen])
for est in ("full", "g4", "g11"):
    row = {}
    for nz_, nx_ in ((1, 1), (2, 1), (3, 1), (5, 1), (1, 2), (1, 3), (3, 3), (5, 3)):
        vals = []
        for p in ((0, 1), (2, 3)):
            cols = [cen] if nx_ == 1 else ([cen, right] if nx_ == 2 else [left, cen, right])
            box = np.mean([take(L[est][p], c_, top_n[cen], range(4, 4 + nz_)).mean(axis=1) for c_ in cols], axis=0)
            vals.append(box)
        a_, b_ = vals
        row[f"{nz_}x{nx_}"] = round(float(np.sqrt(0.5 * ((a_ - b_) ** 2).mean()) / (0.5 * (a_.mean() + b_.mean()))), 4)
    row["independent_values_in_3x1_(5um_at_one_A-scan)"] = round((row["1x1"] / row["3x1"]) ** 2, 2)
    row["independent_values_in_1x2"] = round((row["1x1"] / row["1x2"]) ** 2, 2)
    res["E"][est] = row
    print(f"   {est:5s} within-voxel CV of the box mean:", row)
res["E"]["a_scans"] = int(len(cen))

json.dump(res, open(out_json, "w"), indent=1)
print("written", out_json)
