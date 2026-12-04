"""T-A20, the one case that the built core can run: the speckle factor of a lone capillary of
6.5 um (mean of flow over clean of the projection at the A-scans on its axis; 8 seeds, twenty
depths 60 + u um) over that of a vessel of 60 um. The text: 0.74 within 0.04 (lognormal 0.45,
plus_one)."""
import sys, math
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/tests")
import octa_helpers as h
from vivarium_eye_vessels.octa import acquire as A
from vivarium_eye_vessels.octa.presets import preset, looks_gain
from vivarium_eye_vessels.octa.scene import build_scene

device = preset("angiovue_3mm", **h.PATTERN)
c = device.speckle_cv

def factor(lumen, depths, kind, volumes=(0, 1)):
    ratio_of_means, mean_of_ratios, looks = [], [], []
    for depth in depths:
        tables = h.network([h.vessel((0.0, 0.005), 0.0, lumen, depth, kind=kind)])
        made = build_scene(*tables, h.FLAT, device)
        for volume in volumes:
            sampled = A.cells_at_a_scans(made, device.beam_fwhm_um, volume)
            for seed in range(1, 9):
                proj = A.project(made, sampled, seed, volume, c, ["all"])
                flow, clean = proj.flow["all"][49, 10:90], proj.clean["all"][49, 10:90]
                ratio_of_means.append(flow.mean() / clean.mean())
                mean_of_ratios.append((flow / clean).mean())
                looks.append(proj.looks["all"][49, 10:90].mean())
    return float(np.mean(ratio_of_means)), float(np.mean(mean_of_ratios)), float(np.mean(looks))

with np.errstate(all="raise"):
    wide = factor(60.0, [36.0 + 30.0], h.ARTERY)          # top 6 um under the ILM
    depths = [60.0 + 0.25 * i for i in range(20)]
    for vols, label in (((0,), "volume 0 (fast axis along the vessel)"), ((1,), "volume 1 (fast axis across)"), ((0, 1), "both volumes")):
        cap = factor(6.5, depths, h.CAPILLARY, vols)
        w = factor(60.0, [66.0], h.ARTERY, vols)
        print(f"{label}: capillary factor {cap[0]:.4f} (looks seen on the axis {cap[2]:.3f}); wide vessel factor {w[0]:.4f} (looks {w[2]:.2f}); quotient {cap[0] / w[0]:.4f}")
print("gains: looks_gain(0.45, 2.3) / looks_gain(0.45, 8) =", round(looks_gain(c, 2.3) / looks_gain(c, 8), 4), "; with 1.3 looks:", round(looks_gain(c, 1.3) / looks_gain(c, 8), 4))
