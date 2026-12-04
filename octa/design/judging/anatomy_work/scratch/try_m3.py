import json, numpy as np
import design_layers, m3_depth as m3, netlib as nl
for design in ("mesh", "units", "growth"):
    net = nl.load(design, "fovea3_2001")
    p = nl.pieces(net)
    r = m3.patch_depths(net, p, (-1.0, 0.0), 0.3, design_layers.boundaries(design, "fovea3_2001"))
    print(design, json.dumps(nl.rounded({k: r[k] for k in ("superficial", "intermediate", "deep", "separation_um", "away_from_wide_vessels", "profile_peaks_without_labels", "widest_drawn_vessel_within_0.15mm_um", "share_of_patch_capillary_length_away_from_wide_vessels")}, 4)))
    if "less_the_declared_lowering" in r: print("   less lowering", json.dumps(nl.rounded(r["less_the_declared_lowering"], 4)))
