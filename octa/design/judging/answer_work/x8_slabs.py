"""X8 (fault 13): where do beds 2 and 3 lie by each preset's own slab rule, when the layer file
carries the surface that a device fits (z_rpe) beside Bruch's membrane (z_bm)?

Outer boundaries as the answers define them: z_bm = z_opl_onl + outer (units' closed form, fitted
to Najeeb's totals); ELM to BM = E(r) = 80 + 9 exp(-(r / 0.5)^2) um (Najeeb's total less the sum
of Najeeb's layers: 89 um at the centre, 81 in the inner ring, 79 in the outer ring); z_rpe = z_bm -
0.25 E (assumed share, as the instrument's flat model has it: 20 of 80 um).
Ring 1 to 3 mm from the fovea, eight eyes. Depths of the beds by 2.2 without their noise.
"""
import json
import numpy as np
import rig2
from rig2 import sl
UM = 1e-3
out = {}
g = np.linspace(-3, 3, 600); gx, gy = np.meshgrid(g, g); x, y = gx.ravel(), gy.ravel(); r = np.hypot(x, y)
for seed in (3001, 3002, 3003, 3004, 3005, 3006, 3011, 4242):
    eye = sl.Eye(seed)
    lay = eye.layers(x, y)
    ring = (r > 1.0) & (r < 3.0) & (np.hypot(x - eye.disc[0], y - eye.disc[1]) > eye.disc_radius)
    E = (80.0 + 9.0 * np.exp(-((r / 0.5) ** 2))) * UM
    z_bm = lay["z_rpe"]; z_rpe = z_bm - 0.25 * E
    z3 = lay["z_inl_opl"] - 1.0 * UM
    z2 = np.clip(lay["z_ipl_inl"] + 1.5 * UM, lay["z_gcl_ipl"] + 0.6 * lay["ipl"], lay["z_ipl_inl"] + 0.45 * lay["inl"])
    row = {}
    for name, cut, bottom in (("Zeiss, RPE fit = z_rpe", 0.7 * (z_rpe - 110 * UM), z_rpe - 110 * UM), ("Zeiss, RPE fit = z_bm", 0.7 * (z_bm - 110 * UM), z_bm - 110 * UM),
                              ("Triton", lay["z_ipl_inl"] + 15.6 * UM, lay["z_ipl_inl"] + 70.2 * UM), ("AngioVue", lay["z_ipl_inl"] - 9 * UM, lay["z_opl_onl"] + 9 * UM)):
        d3 = 1e3 * (z3 - cut)[ring]; d2 = 1e3 * (z2 - cut)[ring]
        row[name] = dict(bed3_in_deep=float(((z3 > cut) & (z3 < bottom))[ring].mean()), bed3_within_one_gate_of_the_cut=float((np.abs(d3) < 6.3).mean()),
                         bed3_below_cut_um_p5_median=[float(np.percentile(d3, 5)), float(np.median(d3))], bed2_in_deep=float(((z2 > cut) & (z2 < bottom))[ring].mean()),
                         bed2_below_cut_um_median=float(np.median(d2)))
    out[seed] = row
for name in out[3001]:
    v = [out[s][name] for s in out]
    print(f"{name:26s} bed 3 in the deep slab {100*np.mean([a['bed3_in_deep'] for a in v]):5.1f} % (eyes {100*min(a['bed3_in_deep'] for a in v):.0f} to {100*max(a['bed3_in_deep'] for a in v):.0f}), "
          f"within one gate (6.3 um) of the cut {100*np.mean([a['bed3_within_one_gate_of_the_cut'] for a in v]):.0f} %, below the cut by {np.mean([a['bed3_below_cut_um_p5_median'][1] for a in v]):.1f} um in the median (5th pct {np.mean([a['bed3_below_cut_um_p5_median'][0] for a in v]):.1f}) | "
          f"bed 2 in the deep slab {100*np.mean([a['bed2_in_deep'] for a in v]):5.1f} % (median {np.mean([a['bed2_below_cut_um_median'] for a in v]):.1f} um below the cut)")
json.dump(out, open("x8_slabs.json", "w"), indent=1)
