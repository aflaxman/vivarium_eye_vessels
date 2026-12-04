"""Two additions to Q1 in the lumen of wide vessels (class Wn of vq1.py).
(1) The complex difference |C2 - C1| of a pair. In a voxel filled with blood the two fields are independent, so the
    law of |C2 - C1| does not depend on the bulk phase between the repeats at all: it is computed here WITHOUT any
    phase removal, and again after a random phase ramp per A-scan was put on one repeat, which must change nothing.
    Planted first: synthetic pure flow of one brightness has the Rayleigh CV 0.523, with and without a phase ramp.
(2) Four repeats: the CV of the mean of the three neighbouring pairs and of all six pairs.
    python -I vq1b.py OUTDIR OUT.json
"""
import json, sys
import numpy as np
import vlib as v
out, out_json = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(13)
res = {}
# ---- planted
flow = np.full((v.NX, v.NZ), 30.0)
t = v.synth_place(rng, np.zeros_like(flow), flow, 0.0)
d0 = np.abs(t[1] - t[0])[::3, 20:280:6].ravel()
ramp = np.exp(1j * (rng.uniform(0, 2 * np.pi, (v.NX, 1)) + rng.normal(0, 0.05, (v.NX, 1)) * np.arange(v.NZ)[None, :]))
d1 = np.abs(t[1] * ramp - t[0])[::3, 20:280:6].ravel()
res["planted"] = {"rayleigh_cv": 0.5227, "returned_cv": round(float(d0.std() / d0.mean()), 4), "returned_cv_with_a_random_phase_ramp": round(float(d1.std() / d1.mean()), 4),
                  "mean_ratio_with_ramp": round(float(d1.mean() / d0.mean()), 4)}
print("planted: pure flow, |C2 - C1|: CV", res["planted"])
assert abs(res["planted"]["returned_cv"] - 0.5227) < 0.01 and abs(res["planted"]["returned_cv_with_a_random_phase_ramp"] - 0.5227) < 0.01

idx = np.load(out + "/ascans_index.npz"); sel = np.load(out + "/sel.npz"); A = np.load(out + "/ascans_wc.npy", mmap_mode="r")
ys, xs, kind = idx["y"], idx["x"], idx["kind"]
c1 = np.ascontiguousarray(A[:, 1]); nz = np.sqrt(idx["noise"][ys, 1])[:, None]
foot = sel["foot"][ys, xs]; top = sel["top_n"][ys, xs].astype(int); ln = sel["len_n"][ys, xs].astype(int)
wn = np.nonzero((kind == 1) & foot & (top >= 0) & (ln >= 10) & (top + 40 < v.NZ))[0]
OFF = np.arange(3, 9)
take = lambda x: x[wn[:, None], top[wn][:, None] + OFF[None, :]].ravel()
P6 = ((0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3))
ramp = np.exp(1j * (rng.uniform(0, 2 * np.pi, (len(ys), 4, 1)) + rng.normal(0, 0.05, (len(ys), 4, 1)) * np.arange(v.NZ)[None, None, :])).astype(np.complex64)
for name, c in (("no phase removal", c1), ("a random phase ramp per A-scan and repeat put on top", c1 * ramp)):
    x = {p: take(np.abs(c[:, p[1]] - c[:, p[0]]) / nz) for p in P6}
    one = np.concatenate([x[(0, 1)], x[(2, 3)]])
    d = v.describe(one)
    cvw = float(np.sqrt(0.5 * ((x[(0, 1)] - x[(2, 3)]) ** 2).mean()) / one.mean())
    m3 = np.mean([x[(0, 1)], x[(1, 2)], x[(2, 3)]], axis=0)
    f1, f3 = v.law_fits(one, rng), v.law_fits(m3, rng)
    cc = lambda a, b: float(np.corrcoef(a, b)[0, 1])
    res[name] = {"mean_noise_amplitudes": round(d["mean"], 3), "cv_one_pair": round(d["cv"], 4), "cv_within_voxel": round(cvw, 4), "skew": round(d["skew"], 3), "under_half": round(d["under_half"], 4), "under_quarter": round(d["under_quarter"], 4),
                 "ks_one_pair": {k: round(val["ks"], 4) for k, val in f1.items() if k != "speckle_closed_unscaled"}, "cv_three_pairs": round(float(m3.std() / m3.mean()), 4),
                 "ks_three_pairs": {k: round(val["ks"], 4) for k, val in f3.items() if k != "speckle_closed_unscaled"},
                 "corr_share_a_scan": round(0.5 * (cc(x[(0, 1)], x[(1, 2)]) + cc(x[(1, 2)], x[(2, 3)])), 4), "corr_share_none": round(cc(x[(0, 1)], x[(2, 3)]), 4)}
    print(name, res[name])
# brightness of the blood: the spread of the local mean intensity between voxels explains the gap to the Rayleigh CV
inten = (np.abs(c1) ** 2).mean(axis=1)
loc = take(inten / nz ** 2)
res["spread_of_the_four_repeat_intensity_between_lumen_voxels_cv"] = round(float(loc.std() / loc.mean()), 3)
print("CV between lumen voxels of the mean intensity of the four repeats:", res["spread_of_the_four_repeat_intensity_between_lumen_voxels_cv"], "(one exponential variate averaged over 4 repeats alone gives 0.5)")

# ---- four repeats: three neighbouring pairs against all six
res["four_repeats"] = {}
amp = np.abs(c1)
est = {"full": lambda a, b: v.decor(a[None], b[None]), "intensity_ratio": v.intensity_ratio, "amplitude_ratio": v.amplitude_ratio}
w4 = v.band_windows("g4"); b4 = v.band_amps(c1, w4)
for name in ("full", "g4", "intensity_ratio", "amplitude_ratio"):
    if name == "g4":
        x = {p: take(v.decor(b4[:, :, p[0]], b4[:, :, p[1]])) for p in P6}
    else:
        x = {p: take(est[name](amp[:, p[0]], amp[:, p[1]])) for p in P6}
    cv = lambda arr: float(np.mean(arr, axis=0).std() / np.mean(arr, axis=0).mean())
    e = {"one_pair": round(cv([x[(0, 1)]]), 4), "three_neighbouring_pairs": round(cv([x[(0, 1)], x[(1, 2)], x[(2, 3)]]), 4), "all_six_pairs": round(cv([x[p] for p in P6]), 4)}
    e["three_over_one"] = round(e["three_neighbouring_pairs"] / e["one_pair"], 3); e["six_over_one"] = round(e["all_six_pairs"] / e["one_pair"], 3)
    res["four_repeats"][name] = e
    print("four repeats,", name, e)
json.dump(res, open(out_json, "w"), indent=1)
