"""Two additions.
(A) Raw volume, class Wn: the mean of all six pairs of four repeats: its CV for the complex difference and its law for
    the four-band decorrelation (which P of I2 fits six pairs).
(B) A pointer, synthetic only: what speckle through THIS instrument gives for the brightness of a thin lumen against a
    wide one under a largest-value projection, when nothing else is in the way (static tissue that does not change,
    30 dB; the lumen fills the beam across; blood 5 times, or 1 times, as bright as tissue; no tail). A lumen of h
    rows replaces the tissue; the slab is 87 rows (151 um) about it. Beside it the model's rules.
    python -I vq5.py OUTDIR OUT.json
"""
import json, sys
import numpy as np
import vlib as v
out, out_json = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(17)
res = {}
# ---------------- (A)
idx = np.load(out + "/ascans_index.npz"); sel = np.load(out + "/sel.npz"); A = np.load(out + "/ascans_wc.npy", mmap_mode="r")
ys, xs, kind = idx["y"], idx["x"], idx["kind"]
c1 = np.ascontiguousarray(A[:, 1]); nzs = np.sqrt(idx["noise"][ys, 1])[:, None]
foot = sel["foot"][ys, xs]; top = sel["top_n"][ys, xs].astype(int); ln = sel["len_n"][ys, xs].astype(int)
wn = np.nonzero((kind == 1) & foot & (top >= 0) & (ln >= 10) & (top + 40 < v.NZ))[0]
OFF = np.arange(3, 9)
take = lambda x: x[wn[:, None], top[wn][:, None] + OFF[None, :]].ravel()
P6 = ((0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3))
cd = {p: take(np.abs(c1[:, p[1]] - c1[:, p[0]]) / nzs) for p in P6}
cv = lambda arr: float(np.mean(arr, axis=0).std() / np.mean(arr, axis=0).mean())
res["A_complex_difference"] = {"one_pair": round(cv([cd[(0, 1)]]), 4), "three_neighbouring_pairs": round(cv([cd[p] for p in P6[:3]]), 4), "all_six_pairs": round(cv([cd[p] for p in P6]), 4)}
print("complex difference, CV of the mean of pairs:", res["A_complex_difference"])
b4 = v.band_amps(c1, v.band_windows("g4"))
d4 = {p: take(v.decor(b4[:, :, p[0]], b4[:, :, p[1]])) for p in P6}
m6 = np.mean([d4[p] for p in P6], axis=0)
f = v.law_fits(m6, rng)
res["A_four_bands_six_pair_mean"] = {"cv": round(float(m6.std() / m6.mean()), 4), "under_quarter": round(float((m6 < 0.25 * m6.mean()).mean()), 4), "ks": {k: round(val["ks"], 4) for k, val in f.items() if k != "speckle_closed_unscaled"}}
print("four bands, mean of all six pairs:", res["A_four_bands_six_pair_mean"])
del A, c1, b4

# ---------------- (B)
Z0, SLAB = 140, slice(110, 197)
HS = (0, 3, 4, 5, 8, 12, 17, 22, 27)
LAYS = ("full", "g4", "g11")
W = {lay: (None if lay == "full" else v.band_windows(lay)) for lay in LAYS}
res["B"] = {}
for ratio in (5.0, 1.0):
    acc = {lay: {h: {"slab": [], "lumen": [], "centre": []} for h in HS} for lay in LAYS}
    for rep in range(8):
        for h in HS:
            st = np.full((v.NX, v.NZ), 1000.0); mv = np.zeros((v.NX, v.NZ))
            if h:
                st[:, Z0:Z0 + h] = 0.0; mv[:, Z0:Z0 + h] = 1000.0 * ratio
            t = v.synth_place(rng, st, mv, 1.0)
            for lay in LAYS:
                a = v.band_amps(t, W[lay])
                for p in ((0, 1), (2, 3)):
                    d = v.decor(a[:, p[0]], a[:, p[1]])[::3]
                    acc[lay][h]["slab"].append(d[:, SLAB].max(axis=1))
                    if h:
                        acc[lay][h]["lumen"].append(d[:, Z0:Z0 + h].max(axis=1)); acc[lay][h]["centre"].append(d[:, Z0 + h // 2])
    block = {}
    for lay in LAYS:
        F = {h: float(np.concatenate(acc[lay][h]["slab"]).mean()) for h in HS}
        C = {h: float(np.concatenate(acc[lay][h]["centre"]).mean()) for h in HS if h}
        block[lay] = {"floor_of_the_slab_without_a_lumen": round(F[0], 4), "plateau_slab_27_rows": round(F[27], 4),
                      "by_height_um": {f"{h * v.UM_Z:.1f}": {"one_value_at_the_centre": round(C[h], 4), "slab_over_plateau": round(F[h] / F[27], 3), "slab_over_plateau_from_the_floor": round((F[h] - F[0]) / (F[27] - F[0]), 3),
                                                             "largest_over_one_value": round(F[h] / C[h], 3)} for h in HS if h}}
        print(f"blood {ratio:.0f} x tissue, {lay}: floor {F[0]:.4f}, plateau {F[27]:.4f}; height um: brightness over the plateau / one value at the centre: " + ", ".join(f"{h * v.UM_Z:.0f}: {F[h] / F[27]:.2f} / {C[h]:.3f}" for h in HS if h))
    res["B"][f"blood_{ratio:.0f}x_tissue"] = block
# the model's rules for the same heights (brightness over the plateau of 8 looks)
rules = {}
for name, law, cvv, rule in (("specification: log-normal 0.45, D17", "lognormal", 0.45, "D17"), ("log-normal 0.45, I1", "lognormal", 0.45, "I1"), ("Weibull 0.60, D17", "weibull", 0.60, "D17"), ("Weibull 0.60, I1", "weibull", 0.60, "I1")):
    g8 = v.gain_of_law(law, cvv, 8)
    rules[name] = {f"{h * v.UM_Z:.1f}": round(v.gain_of_law(law, cvv, min(8.0, 1 + h * v.UM_Z / 5 if rule == "D17" else max(1.0, h * v.UM_Z / 5))) / g8, 3) for h in HS if h}
    print(name, rules[name])
res["B"]["model_rules_brightness_over_plateau"] = rules
json.dump(res, open(out_json, "w"), indent=1)
