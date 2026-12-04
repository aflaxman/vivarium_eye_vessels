"""Q2, capillaries under a largest-value projection: the mean of the largest value of a short stretch of depth about
a capillary over the mean of one value at its centre, read as a number of independent draws from the centre's own
law; the same for stretches of equal length inside wide lumens and in matched static tissue.
    python -I q2_cap_max.py CAP_PROFILES.npz Q1_SAMPLES.npz OUT.json
"""
import sys, json
import numpy as np

cap_src, w_src, out = sys.argv[1:4]
c = np.load(cap_src); row = {r: i for i, r in enumerate(c["rows"])}; off = c["offsets"]; c0 = int(np.nonzero(off == 0)[0][0])
d = np.load(w_src); prow = {r: i for i, r in enumerate(d["prof_rows"])}; P = d["profiles"]; M = d["prof_meta"]; poff = d["prof_offsets"]; z0 = int(np.nonzero(poff == 0)[0][0])
cal = M[:, 3]


def draws(gain, single):
    srt = np.sort(single); u = (np.arange(len(srt)) + 0.5) / len(srt)
    ns = np.concatenate([np.arange(1, 10, 0.1), np.arange(10, 61, 1.0)])
    g = np.array([np.trapezoid(srt * n * u ** (n - 1), u) / single.mean() for n in ns])
    return float(np.interp(gain, g, ns))


res = {}
print("stretch about the centre (samples of 1.74 um): mean of the largest over the mean at the centre, and draws from the centre's law with that largest")
for e in ("d1", "d4"):
    res[e] = {}
    for name, arr, cen in (("capillary", c["cap"], c0), ("static control", c["static"], c0)):
        a = np.concatenate([arr[:, row[f"{e}_01"], :], arr[:, row[f"{e}_23"], :]])
        single = a[:, cen]
        r = {}
        for L in (1, 3, 5, 9, 13):
            g = float(a[:, cen - L // 2:cen + L // 2 + 1].max(axis=1).mean() / single.mean())
            r[f"{L} samples ({L * 1.74:.0f} um)"] = [round(g, 3), round(draws(g, single), 2)]
        res[e][name] = r; print(f"  {e}, {name}: {r}")
    big = cal >= 35
    a = np.concatenate([P[big][:, prow[f"{e}_01"], :], P[big][:, prow[f"{e}_23"], :]])
    cen = z0 + 10; single = a[:, cen]; r = {}
    for L in (1, 3, 5, 9, 13):
        g = float(a[:, cen - L // 2:cen + L // 2 + 1].max(axis=1).mean() / single.mean())
        r[f"{L} samples ({L * 1.74:.0f} um)"] = [round(g, 3), round(draws(g, single), 2)]
    res[e]["inside wide lumen (>= 35 um)"] = r; print(f"  {e}, inside wide lumen: {r}")
    # level of the largest of 9 samples: capillary against wide lumen
    ac = np.concatenate([c["cap"][:, row[f"{e}_01"], :], c["cap"][:, row[f"{e}_23"], :]]); 
    res[e]["largest_of_9_samples_capillary_over_wide"] = round(float(ac[:, c0 - 4:c0 + 5].max(axis=1).mean() / a[:, cen - 4:cen + 5].max(axis=1).mean()), 3)
    res[e]["centre_value_capillary_over_wide"] = round(float(ac[:, c0].mean() / a[:, cen].mean()), 3)
    print(f"  {e}: capillary over wide lumen: one value {res[e]['centre_value_capillary_over_wide']}, largest of 9 samples {res[e]['largest_of_9_samples_capillary_over_wide']}")
json.dump(res, open(out, "w"), indent=1)
