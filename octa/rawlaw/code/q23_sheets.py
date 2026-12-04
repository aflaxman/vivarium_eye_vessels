"""Two sheets from the results of q23_analyse.py, q2_cap_max.py and the profiles: the looks of a lumen against its
calibre (Q2) with the model's two rules, and the tail under a vessel as a share of the lumen's signal (Q3).
    python -I q23_sheets.py Q2_Q3.json Q2_CAP_MAX.json Q3_CAP_TAIL.json Q1_SAMPLES.npz SHEETDIR
"""
import sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

r = json.load(open(sys.argv[1])); cm = json.load(open(sys.argv[2])); ct = json.load(open(sys.argv[3])); src, sheets = sys.argv[4:6]
UM = 1.74
W = r["wide_vessels"]
h = np.array([W[k]["median_calibre_um"] for k in W])
fig, ax = plt.subplots(1, 2, figsize=(14, 5.2))
hh = np.linspace(0, 60, 200)
for a_ in ax:
    a_.plot(hh, np.minimum(1 + hh / 5, 8), "k--", lw=1, label="D17: 1 + h / 5 um, 8 seen")
    a_.plot(hh, np.minimum(np.maximum(1, hh / 5), 8), "k:", lw=1.2, label="I1: max(1, h / 5 um), 8 seen")
ax[0].plot(h, [W[k]["independent_values_in_lumen_d1"] for k in W], "o-", color="tab:blue", label="full spectrum")
ax[0].plot(h, [W[k]["independent_values_in_lumen_complex_difference"] for k in W], "s-", color="tab:green", label="complex difference")
ax[0].plot(h, [W[k]["independent_values_in_lumen_d4"] for k in W], "^-", color="tab:red", label="4 bands")
syn = r["synthetic_lumen"]
ax[0].plot([4 * UM, 12 * UM, 30 * UM], [syn[k]["independent_values_in_the_lumen_d1"] for k in ("4", "12", "30")], "o--", color="tab:blue", mfc="none", label="synthetic lumen, full spectrum")
ax[0].plot([4 * UM, 12 * UM, 30 * UM], [syn[k]["independent_values_in_the_lumen_d4"] for k in ("4", "12", "30")], "^--", color="tab:red", mfc="none", label="synthetic lumen, 4 bands")
ax[0].set_title("independent values in the lumen along depth\n(variance of one value over variance of the mean; two independent pairs)", fontsize=9)
ax[1].plot(h, [W[k]["draws_with_that_largest_d1"] for k in W], "o-", color="tab:blue", label="wide lumen, full spectrum")
ax[1].plot(h, [W[k]["draws_with_that_largest_d4"] for k in W], "^-", color="tab:red", label="wide lumen, 4 bands")
for e, colr, mk in (("d1", "tab:blue", "o"), ("d4", "tab:red", "^")):
    c = cm[e]["capillary"]; xs = [5.2, 8.7, 15.7, 22.6]; ys = [c[k][1] for k in list(c)[1:]]
    ax[1].plot(xs, ys, mk + "-.", color=colr, mfc="none", label=f"capillary, stretch about its centre ({'full spectrum' if e == 'd1' else '4 bands'})")
ax[1].set_title("what the largest value is worth: independent draws from the single-voxel law\nwith the same mean of the largest (lumen: its height; capillary: length of the stretch)", fontsize=9)
ax[1].set_ylim(0, 26)
for a_ in ax:
    a_.set_xlabel("height of the lumen = calibre from the en face width, um (capillaries: stretch of depth, um)"); a_.set_ylabel("number"); a_.legend(fontsize=7); a_.grid(alpha=0.3)
plt.suptitle("Q2: the looks of a lumen by its height, against the model's two rules (one volume, custom system; axial resolution 5.3 um in tissue, band tomograms 4 times coarser)", fontsize=9)
plt.tight_layout(); plt.savefig(f"{sheets}/q2_looks_by_calibre.png", dpi=80); plt.close()

d = np.load(src); rows = {x: i for i, x in enumerate(d["prof_rows"])}; P = d["profiles"]; M = d["prof_meta"]; off = d["prof_offsets"]; z0 = int(np.nonzero(off == 0)[0][0])
cal = M[:, 3]; on = M[:, 4] > 0
g = lambda n: P[:, rows[n], :]
d4m = (g("d4_01") + g("d4_12") + g("d4_23")) / 3
mp = (g("cdiff_01") ** 2 + g("cdiff_12") ** 2 + g("cdiff_23") ** 2) / 6 - 1
own = (10 ** (g("own_db_01") / 10) + 10 ** (g("own_db_12") / 10) + 10 ** (g("own_db_23") / 10)) / 3 - 1
fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
for (lo, hi), colr in zip(((15, 25), (25, 35), (35, 45), (45, 60)), ("tab:blue", "tab:green", "tab:orange", "tab:red")):
    sel = (cal >= lo) & (cal < hi) & on
    hs = int(round(np.median(cal[sel]) / UM))
    below = np.arange(0, 150 - hs)
    for a_, v in zip(ax, (d4m, mp, own)):
        m = v[sel].mean(axis=0)
        lum = m[z0 + 2:z0 + max(hs, 4)].mean()
        a_.plot(below * UM, m[z0 + hs + below] / lum, color=colr, label=f"{lo}-{hi} um")
c4 = ct["amplitude decorrelation, 4 bands"]["excess_over_peak_excess"]; cp = ct["moving power |dC|^2 / 2N - 1 (noise units)"]["excess_over_peak_excess"]
for a_, c in ((ax[0], c4), (ax[1], cp)):
    a_.plot([17.5, 40, 62.5], [c["10 to 25 um below"], c["30 to 50 um below"], c["50 to 75 um below"]], "ks--", ms=4, label="capillary: excess over matched static tissue\n(share of the excess at the capillary)")
ax[0].set_title("amplitude decorrelation, 4 bands: under the lumen over in the lumen", fontsize=9); ax[1].set_title("moving power (|dC|^2 / 2N - 1): under over in the lumen", fontsize=9); ax[2].set_title("structure (signal over noise): under over in the lumen (the shadow)", fontsize=9)
ax[1].set_yscale("log"); ax[2].set_yscale("log")
for a_ in ax:
    a_.set_xlabel("depth under the bottom of the lumen (top + calibre), um in tissue"); a_.legend(fontsize=7); a_.grid(alpha=0.3)
plt.suptitle("Q3: under a vessel. Wide vessels by calibre (axis A-scans; the bright outer band lies 150 to 230 um under them), and capillaries", fontsize=9)
plt.tight_layout(); plt.savefig(f"{sheets}/q3_tail.png", dpi=80)
