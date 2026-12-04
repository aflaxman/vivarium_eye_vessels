"""Q2/Q3, capillaries: the depth profile about a capillary against static A-scans matched in depth and signal.
The static control of q2_cap_pass.py is weighted so that it has the capillaries' distribution of relative depth
(steps of 0.1) and neighbour SNR (steps of 3 dB); the excess is taken row by row.
    python -I q3_cap_tail.py CAP_PROFILES.npz OUT.json SHEET.png
"""
import sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, out, sheet = sys.argv[1:4]
UM = 1.74
c = np.load(src)
row = {r: i for i, r in enumerate(c["rows"])}; off = c["offsets"]; c0 = int(np.nonzero(off == 0)[0][0])
cap, stat, cm, sm = c["cap"], c["static"], c["cap_meta"], c["static_meta"]
key = lambda m: (np.floor(m[:, 3] / 0.1).astype(int), np.floor(m[:, 4] / 3.0).astype(int))
kc, ks = key(cm), key(sm)
from collections import Counter
cc = Counter(zip(*kc)); cs = Counter(zip(*ks))
w = np.array([cc.get(k, 0) / cs[k] for k in zip(*ks)], float)
usable = sum(v for k, v in cc.items() if k in cs) / len(cm)
w /= w.sum()
res = {"capillary_profiles": int(len(cap)), "static_profiles": int(len(stat)), "share_of_capillaries_with_a_matched_control_cell": round(float(usable), 3),
       "effective_number_of_controls": round(float(1 / (w ** 2).sum()), 0)}
print(res)
g = lambda arr, name: arr[:, row[name], :]
fig, ax = plt.subplots(1, 3, figsize=(17, 4.6))
for a_, (name, lab) in zip(ax, (("d1", "amplitude decorrelation, full spectrum"), ("d4", "amplitude decorrelation, 4 bands"), ("mp", "moving power |dC|^2 / 2N - 1 (noise units)"))):
    if name == "mp":
        f = lambda arr: (g(arr, "cdiff_01") ** 2 + g(arr, "cdiff_12") ** 2 + g(arr, "cdiff_23") ** 2) / 6 - 1
    else:
        f = lambda arr: (g(arr, f"{name}_01") + g(arr, f"{name}_12") + g(arr, f"{name}_23")) / 3
    mc = f(cap).mean(axis=0); ms = (f(stat) * w[:, None]).sum(axis=0)
    exc = mc - ms
    pk = exc[c0 - 2:c0 + 3].max()
    lo, hi = c0, c0
    while lo > 0 and exc[lo - 1] > 0.5 * pk: lo -= 1
    while hi < len(exc) - 1 and exc[hi + 1] > 0.5 * pk: hi += 1
    r = {"capillary_at_centre": round(float(mc[c0]), 4), "matched_static_at_centre": round(float(ms[c0]), 4), "peak_excess": round(float(pk), 4),
         "extent_at_half_height_um": round(float((hi - lo + 1) * UM), 1),
         "excess_over_peak_excess": {"10 to 25 um above": round(float(exc[c0 - 14:c0 - 5].mean() / pk), 3), "10 to 25 um below": round(float(exc[c0 + 6:c0 + 15].mean() / pk), 3),
                                     "30 to 50 um below": round(float(exc[c0 + 17:c0 + 29].mean() / pk), 3), "50 to 75 um below": round(float(exc[c0 + 29:c0 + 44].mean() / pk), 3)}}
    res[lab] = r; print(lab, r)
    a_.plot(off * UM, mc, "r-", label="capillary A-scans"); a_.plot(off * UM, ms, "b--", label="static A-scans, matched in depth and SNR"); a_.plot(off * UM, exc, "k-", lw=0.8, label="excess")
    a_.set_title(lab, fontsize=9); a_.set_xlabel("depth about the capillary, um in tissue (centre from the neighbouring places)"); a_.legend(fontsize=7); a_.axhline(0, color="0.6", lw=0.5)
plt.tight_layout(); plt.savefig(sheet, dpi=75)
json.dump(res, open(out, "w"), indent=1)
