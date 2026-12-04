"""Q2 to Q4 again, independently, and the refutation attempts that bear on them.
  F  correlation of a look along depth, by band layout, in the lumen, under it and in static tissue
  G  the gain of the largest value over a stretch: lumen by calibre, the SAME stretch whatever the calibre, the tail,
     static tissue (does the measure see a lumen?)
  H  the height of a lumen measured in depth against the en face calibre
  J  slabs of static tissue (the avascular core): level and grain of the largest value by thickness, with and
     without a mask on weak signal
  L  the law of the model's cell (3 rows at one A-scan) with one pair and with the three pairs of four repeats
    python -I vq2.py OUTDIR OUT.json
"""
import json
import sys

import numpy as np
import vlib as v

out, out_json = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(9)
idx = np.load(out + "/ascans_index.npz")
sel = np.load(out + "/sel.npz")
A = np.load(out + "/ascans_wc.npy", mmap_mode="r")
ys, xs, kind = idx["y"], idx["x"], idx["kind"]
c1 = np.ascontiguousarray(A[:, 1])
N = len(ys)
P3 = ((0, 1), (1, 2), (2, 3))
res = {}


def looks(c, layout):
    w = None if layout == "full" else v.band_windows(layout)
    a = v.band_amps(c, w)
    return {p: v.decor(a[:, :, p[0]], a[:, :, p[1]]).astype(np.float32) for p in P3}


LAY = ("full", "g2_0.5", "g3_0.3333", "g4", "h4", "g11")
L = {lay: looks(c1, lay) for lay in LAY}
amp = np.abs(c1)
snr = (amp ** 2).mean(axis=1) / idx["noise"][ys, 1][:, None]
pdiff = np.mean([(amp[:, a] - amp[:, b]) ** 2 for a, b in P3], axis=0) / idx["noise"][ys, 1][:, None]     # un-normalised: moving power in noise powers
foot = sel["foot"][ys, xs]
top_n, len_n = sel["top_n"][ys, xs].astype(int), sel["len_n"][ys, xs].astype(int)
ilm, zez = sel["ilm"][ys, xs].astype(int), sel["zez"][ys, xs].astype(int)
ccal, cridge, cwide = sel["col_calibre"][ys, xs], sel["col_ridge"][ys, xs], sel["col_wide"][ys, xs]
take = lambda x, ii, tops, offs: x[ii[:, None], tops[:, None] + np.asarray(offs)[None, :]]
wn = np.nonzero((kind == 1) & foot & (top_n >= 0) & (len_n >= 10) & (top_n + 140 < v.NZ))[0]
core = np.nonzero(kind == 2)[0]


def autocorr(d, maxlag=14):
    var = (d ** 2).mean()
    return np.array([1.0] + [float((d[:, :-k] * d[:, k:]).mean() / var) for k in range(1, maxlag + 1)])


def corr_length(rho):
    s = 1.0
    for r in rho[1:]:
        if r < 0.02:
            break
        s += 2 * r
    return float(s)


print("== F. correlation of one look along depth (difference of the two independent pairs), lags of one sample (1.74 um)")
res["F"] = {}
long_ = wn[len_n[wn] >= 24]
deep_core = core[(zez[core] - ilm[core]) >= 50]
for lay in LAY:
    row = {}
    for cname, ii, tops, offs in (("lumen (runs of 24 rows and more, rows 2 to 21 under the top)", long_, top_n[long_], range(2, 22)),
                                  ("under the vessel, rows 45 to 84 under the top", wn, top_n[wn], range(45, 85)),
                                  ("static core, rows 6 to 45 under the inner limiting membrane", deep_core, ilm[deep_core], range(6, 46))):
        d = take(L[lay][(0, 1)], ii, tops, offs) - take(L[lay][(2, 3)], ii, tops, offs)
        rho = autocorr(d)
        row[cname] = {"rho_lags_1_to_6": [round(float(r), 3) for r in rho[1:7]], "samples_per_independent_value": round(corr_length(rho), 2), "um_per_independent_value": round(corr_length(rho) * v.UM_Z, 1)}
    res["F"][lay] = row
    print(f"   {lay:10s} lumen {row[list(row)[0]]['rho_lags_1_to_6']} -> {row[list(row)[0]]['um_per_independent_value']} um; under the vessel {row[list(row)[1]]['um_per_independent_value']} um; static core {row[list(row)[2]]['um_per_independent_value']} um")

print("== G. gain of the largest value over a stretch that begins one row under the top (mean of the largest / mean of one value), and the draws it is worth")
BINS = ((15, 25), (25, 35), (35, 45), (45, 60))
STRETCH = (1, 3, 5, 9, 13, 17, 22, 27)
res["G"] = {}
for lay in ("g4", "h4", "g11", "full"):
    X = {p: L[lay][p] for p in ((0, 1), (2, 3))}
    single = np.concatenate([take(X[p], wn, top_n[wn], range(3, 9)).ravel() for p in X])
    row = {"single_mean": round(float(single.mean()), 4)}
    def gain(ii, tops, offs, ref=single):
        big = np.concatenate([take(X[p], ii, tops, offs).max(axis=1) for p in X])
        g = float(big.mean() / ref.mean())
        return round(g, 3), round(v.draws_from_gain(g, ref), 2)
    # (1) the colleague's bins on the colleague's ridge pixels (inside my footprint, my tops): lumen = h rows from the top, h = calibre
    by_bin = {}
    for lo, hi in BINS:
        ii = wn[cridge[wn] & (ccal[wn] >= lo) & (ccal[wn] < hi)]
        if len(ii) < 20:
            continue
        h = int(round(np.median(ccal[ii]) / v.UM_Z))
        entry = {"a_scans": int(len(ii)), "median_calibre_um": round(float(np.median(ccal[ii])), 1), "rows": h, "gain_draws_over_the_lumen": gain(ii, top_n[ii], range(1, 1 + h))}
        entry["gain_draws_by_stretch_rows"] = {str(s): gain(ii, top_n[ii], range(1, 1 + s)) for s in STRETCH}
        by_bin[f"{lo}-{hi}um"] = entry
    row["by_calibre_bin"] = by_bin
    # (2) all of Wn, by stretch; (3) the tail 45 rows and more under the top; (4) the static core; each against ITS OWN single value
    row["wide_all_by_stretch"] = {str(s): gain(wn, top_n[wn], range(1, 1 + s)) for s in STRETCH}
    tail_single = np.concatenate([take(X[p], wn, top_n[wn], range(45, 51)).ravel() for p in X])
    row["under_the_vessel_from_row_45_by_stretch"] = {str(s): gain(wn, top_n[wn], range(45, 45 + s), tail_single) for s in STRETCH}
    core_single = np.concatenate([take(X[p], deep_core, ilm[deep_core], range(8, 14)).ravel() for p in X])
    row["static_core_by_stretch"] = {str(s): gain(deep_core, ilm[deep_core], range(8, 8 + s), core_single) for s in STRETCH}
    res["G"][lay] = row
    print(f"   {lay}: one value {row['single_mean']}")
    for b, e in by_bin.items():
        print(f"      bin {b} ({e['a_scans']} A-scans, {e['median_calibre_um']} um = {e['rows']} rows): over the lumen gain {e['gain_draws_over_the_lumen'][0]} = {e['gain_draws_over_the_lumen'][1]} draws; by stretch " + ", ".join(f"{s}: {g[0]}" for s, g in e["gain_draws_by_stretch_rows"].items()))
    for cname in ("wide_all_by_stretch", "under_the_vessel_from_row_45_by_stretch", "static_core_by_stretch"):
        print(f"      {cname}: " + ", ".join(f"{s}: {g[0]} ({g[1]})" for s, g in row[cname].items()))

print("== H. the height of the lumen in depth: where the un-normalised moving power (mean squared amplitude difference) and the structure stand, by the colleague's calibre bin")
res["H"] = {}
offs = np.arange(-12, 80)
for lo, hi in BINS:
    ii = wn[cridge[wn] & (ccal[wn] >= lo) & (ccal[wn] < hi)]
    if len(ii) < 20:
        continue
    ii = ii[top_n[ii] >= 14]
    mp = take(pdiff, ii, top_n[ii], offs).mean(axis=0)
    ms = take(snr, ii, top_n[ii], offs).mean(axis=0)
    md = np.mean([take(L["g4"][p], ii, top_n[ii], offs) for p in P3], axis=(0, 1))
    entry = {"a_scans": int(len(ii)), "median_calibre_um": round(float(np.median(ccal[ii])), 1)}
    for name, m in (("moving_power", mp), ("structure", ms)):
        z0 = 12
        base_above = float(m[:6].mean())
        k = int(np.argmax(m[z0:z0 + 40]))
        plateau = float(np.sort(m[z0:z0 + 40])[-5:].mean())
        base_below = float(m[z0 + 55:z0 + 68].mean())
        # falling edge: first row after the peak where the mean is under the midpoint between plateau and the level 95 to 118 um under the top
        mid_dn = 0.5 * (plateau + base_below)
        dn = z0 + k + int(np.argmax(m[z0 + k:] < mid_dn))
        mid_up = 0.5 * (plateau + base_above)
        up = int(np.argmax(m >= mid_up))
        entry[name] = {"plateau": round(plateau, 1), "above": round(base_above, 1), "55_to_68_rows_under_the_top": round(base_below, 1), "extent_um_between_half_heights": round(float((dn - up) * v.UM_Z), 1)}
    entry["decorrelation_g4_at_rows_3-8_/_20-30_/_40-60_under_the_top"] = [round(float(md[12 + 3:12 + 9].mean()), 4), round(float(md[12 + 20:12 + 31].mean()), 4), round(float(md[12 + 40:12 + 61].mean()), 4)]
    res["H"][f"{lo}-{hi}um"] = entry
    print(f"   bin {lo}-{hi} um:", entry)

print("== J. slabs of static tissue (avascular core), from 6 rows (10 um) under the inner limiting membrane: level (mean over A-scans) and grain (SD over A-scans)")
res["J"] = {}
room = (zez[core] + 30) - (ilm[core] + 6)
sn_core = snr[core]
for lay in ("g4", "full"):
    X01, X23 = L[lay][(0, 1)][core], L[lay][(2, 3)][core]
    X3 = np.mean([L[lay][p][core] for p in P3], axis=0)
    rowj = {}
    for um in (20, 40, 60, 80, 100, 120, 150):
        rows = int(round(um / v.UM_Z))
        ok = room >= rows
        if ok.sum() < 200:
            continue
        ii = np.nonzero(ok)[0]
        offs_ = np.arange(6, 6 + rows)
        a_, b_, m3 = take(X01, ii, ilm[core][ii], offs_), take(X23, ii, ilm[core][ii], offs_), take(X3, ii, ilm[core][ii], offs_)
        s_ = take(sn_core, ii, ilm[core][ii], offs_)
        mx = np.concatenate([a_.max(axis=1), b_.max(axis=1)])
        mn = np.concatenate([a_.mean(axis=1), b_.mean(axis=1)])
        e = {"a_scans": int(ok.sum()), "largest_one_pair": [round(float(mx.mean()), 4), round(float(mx.std()), 4)], "mean_one_pair": [round(float(mn.mean()), 4), round(float(mn.std()), 4)],
             "largest_of_3_pair_mean": [round(float(m3.max(axis=1).mean()), 4), round(float(m3.max(axis=1).std()), 4)]}
        # a device's mask on weak signal: voxels under 6 dB (local signal of the four repeats) count as zero
        for thr_db in (6.0, 10.0):
            keep = s_ >= 10 ** (thr_db / 10)
            mk = np.concatenate([np.where(keep, a_, 0).max(axis=1), np.where(keep, b_, 0).max(axis=1)])
            e[f"largest_one_pair_masked_under_{thr_db:.0f}dB"] = [round(float(mk.mean()), 4), round(float(mk.std()), 4), round(float(keep.mean()), 3)]
        rowj[f"{um}um"] = e
    res["J"][lay] = rowj
    print(f"   {lay}:")
    for k_, e in rowj.items():
        print(f"      {k_:6s} ({e['a_scans']} A-scans): largest of one pair level {e['largest_one_pair'][0]} grain {e['largest_one_pair'][1]}; mean {e['mean_one_pair']}; largest of the 3-pair mean {e['largest_of_3_pair_mean']}; masked under 6 dB {e['largest_one_pair_masked_under_6dB']}; under 10 dB {e['largest_one_pair_masked_under_10dB']}")

print("== L. the law of the model's cell (mean of 3 rows at one A-scan, rows 4 to 6 under the top), one pair and the three pairs of four repeats")
res["L"] = {}
for lay in ("full", "g4", "g11"):
    one = take(L[lay][(0, 1)], wn, top_n[wn], range(4, 7)).mean(axis=1)
    three = np.mean([take(L[lay][p], wn, top_n[wn], range(4, 7)).mean(axis=1) for p in P3], axis=0)
    e = {}
    for name, x in (("cell_one_pair", one), ("cell_three_pairs", three)):
        f = v.law_fits(x, rng)
        d = v.describe(x)
        e[name] = {"cv": round(d["cv"], 4), "under_half": round(d["under_half"], 4), "under_quarter": round(d["under_quarter"], 4), "ks": {k: round(val["ks"], 4) for k, val in f.items() if k != "speckle_closed_unscaled"},
                   "law_under_quarter": {k: round(val["under_quarter"], 4) for k, val in f.items() if "under_quarter" in val}}
    res["L"][lay] = e
    print(f"   {lay}:", e)

json.dump(res, open(out_json, "w"), indent=1)
print("written", out_json)
