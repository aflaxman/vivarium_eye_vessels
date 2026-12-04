"""One sheet of the verification: (a) the gain of the largest value by stretch, whatever the tissue; (b) the grain of
the static floor by slab thickness, plain and with a mask on weak signal; (c) the tail's share by calibre under three
choices of A-scans; (d) the capillary class by the threshold of its choice.
    python -I vsheet.py OUTDIR SHEETDIR
"""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
out, sheets = sys.argv[1], sys.argv[2]
q2, q3, md = json.load(open(out + "/vq2.json")), json.load(open(out + "/vq3.json")), json.load(open(out + "/vmodel.json"))
UM = 1.74
fig, ax = plt.subplots(2, 2, figsize=(14, 10))
a = ax[0, 0]
G = q2["G"]["g4"]
cols = {"15-25um": "#1f77b4", "25-35um": "#2ca02c", "35-45um": "#ff7f0e", "45-60um": "#d62728"}
for b, e in G["by_calibre_bin"].items():
    s = sorted(int(k) for k in e["gain_draws_by_stretch_rows"])
    a.plot([k * UM for k in s], [e["gain_draws_by_stretch_rows"][str(k)][0] for k in s], "-o", color=cols[b], ms=3, label=f"vessels of {b.replace('um', ' um')}")
    a.plot([e["rows"] * UM], [e["gain_draws_over_the_lumen"][0]], "s", color=cols[b], ms=9, mfc="none")
for name, lab, st in (("under_the_vessel_from_row_45_by_stretch", "under the vessels, from 78 um under the top (tail)", "k--"), ("static_core_by_stretch", "static tissue (avascular core)", "k:")):
    s = sorted(int(k) for k in G[name])
    a.plot([k * UM for k in s], [G[name][str(k)][0] for k in s], st, label=lab)
a.set_xlabel("length of the stretch along depth, um in tissue"); a.set_ylabel("mean of the largest value / mean of one value")
a.set_title("(a) Gain of the largest value, four bands, one pair.\nSquares: stretch = en face calibre (the colleague's 'looks of a lumen')", fontsize=10); a.legend(fontsize=8); a.grid(alpha=0.3)
a = ax[0, 1]
for lay, c in (("g4", "#1f77b4"), ("full", "#d62728")):
    J = q2["J"][lay]; um = [int(k[:-2]) for k in J]
    for key, st, lab in (("largest_one_pair", "-o", "plain"), ("largest_one_pair_masked_under_6dB", "--s", "voxels under 6 dB set to zero"), ("largest_one_pair_masked_under_10dB", ":^", "voxels under 10 dB set to zero")):
        a.plot(um, [J[k][key][1] for k in J], st, color=c, ms=4, label=f"{'four bands' if lay == 'g4' else 'full spectrum'}, {lab}")
a.set_xlabel("thickness of the slab of static tissue, um"); a.set_ylabel("grain: SD over A-scans of the largest value")
a.set_title("(b) Static floor (avascular core, 1,159 A-scans): the grain by thickness", fontsize=10); a.legend(fontsize=7); a.grid(alpha=0.3)
a = ax[1, 0]
I = q3["I"]; bins = list(I["colleague_calibre"]); x = [float(b.split("-")[0]) / 2 + float(b.split("-")[1][:-2]) / 2 for b in bins]
a.errorbar(x, [I["colleague_calibre"][b]["share_on_ridge"] for b in bins], yerr=[I["colleague_calibre"][b]["share_on_ridge_se"] for b in bins], fmt="-o", label="the colleague's ridge and calibre, my tail map")
a.plot(x, [I["colleague_calibre"][b]["share_whole_mask"] for b in bins], "-s", label="the colleague's whole mask")
a.plot(x[:len(I["my_mask_and_width"])], [I["my_mask_and_width"][b]["share_on_ridge"] for b in I["my_mask_and_width"]], "-^", label="my mask and width from the inner slab")
a.plot(x, [I["colleague_calibre"][b]["share_on_ridge_only_inside_my_tail_footprint"] for b in bins], ":x", color="gray", label="ridge pixels chosen BY the tail (a cut: what not to do)")
a.plot(x, [0.50, 0.49, 0.70, 0.84], "k--", lw=0.8, label="raw_answer.md")
a.set_xlabel("en face calibre, um"); a.set_ylabel("tail on the bright outer band / lumen's excess"); a.set_ylim(0, 1); a.set_title("(c) The tail's weight 150 um and more under a wide vessel", fontsize=10); a.legend(fontsize=7); a.grid(alpha=0.3)
a = ax[1, 1]
K = q3["K"]; th = [float(k) for k in K][:-1]
a.plot(th, [K[k]["mean_over_wide_lumen"] for k in K][:-1], "-o", label="mean of the look / wide lumen")
a.plot(th, [K[k]["cv"] for k in K][:-1], "-s", label="CV of the look")
a.plot(th, [K[k]["share_of_core_voxels_that_pass"] / max(K[k]["share_of_bed_voxels"], 1e-9) for k in K][:-1], ":^", color="gray", label="static voxels passing / bed voxels passing")
a.axhspan(0.83, 0.92, color="orange", alpha=0.2, label="raw_answer.md: 0.83 to 0.92")
a.set_xlabel("threshold of the choice (decorrelation of the neighbouring places and of the other pair)"); a.set_title("(d) 'Capillary voxels': the look of pair (0,1) by the threshold that chose them", fontsize=10); a.legend(fontsize=7); a.grid(alpha=0.3)
plt.tight_layout(); plt.savefig(sheets + "/v_checks.png", dpi=80)
