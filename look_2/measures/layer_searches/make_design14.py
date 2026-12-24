import json
M = {"lines.MEND_FEET": 2, "lines.MEND_WALLS": 1, "side_trees.MEND_OTHERS": 1, "side_trees.MEND_MATES": 1, "side_trees.MEND_ASIDE": 1, "wiring.MEND_TURN": 1, "wiring.LEAVES_MOST_DEG": 125.0, "lines.TIED_ARTERY": 0.0, "capillaries.NEAR": 0.6}
V = {
 "p:side_tree_keep_um": ["lin", 19.2, 1.5, 15.0, 24.0], "p:side_tree_taper_um.0": ["lin", 21.0, 2.5, 14.0, 28.0], "p:side_tree_taper_um.1": ["log", 28.0, 0.25, 10.0, 60.0], "p:side_tree_end_turn_deg": ["lin", 52.0, 9.0, 30.0, 90.0],
 "m:wiring.STEP_UM_PER_MM": ["log", 12.0, 0.35, 4.0, 40.0], "p:side_tree_zone_rise_um": ["log", 42.0, 0.2, 20.0, 90.0], "p:side_tree_every": ["log", 0.28, 0.12, 0.18, 0.42], "p:side_tree_fill_every": ["log", 0.55, 0.15, 0.35, 0.9], "p:side_tree_fill_farthest": ["lin", 0.195, 0.015, 0.15, 0.26],
 "p:side_tree_ring_broken": ["lin", 0.30, 0.14, 0.0, 0.75], "p:side_tree_rim_gap": ["log", 0.564, 0.15, 0.3, 1.0],
 "p:line_amount": ["log", 1.16, 0.08, 0.85, 1.6], "p:line_steer": ["log", 4.5, 0.25, 2.0, 9.0], "p:line_steer_uneven": ["lin", 0.7, 0.15, 0.2, 1.0], "p:line_uneven": ["lin", 0.41, 0.09, 0.1, 0.8], "p:line_join_share": ["lin", 0.48, 0.12, 0.1, 0.9], "p:line_join_mm": ["log", 0.0542, 0.12, 0.035, 0.09],
 "m:lines.FREE_ARTERY": ["lin", 0.036, 0.006, 0.02, 0.055], "p:line_beyond_vein": ["lin", 0.013, 0.004, 0.004, 0.03], "p:line_wiggle_deg": ["lin", 20.0, 4.0, 8.0, 32.0], "p:line_wander_deg": ["lin", 11.3, 3.0, 2.0, 20.0], "p:line_lumen_sd": ["log", 0.0435, 0.5, 0.01, 0.2], "p:line_lean": ["log", 1.2, 0.45, 0.25, 3.2], "p:line_left_out": ["lin", 0.0224, 0.012, 0.0, 0.08], "p:line_edge_level": ["lin", 0.2, 0.08, 0.0, 0.45],
 "c:overlap_b": ["log", 0.494, 0.1, 0.35, 0.75], "c:speckle_cv": ["lin", 0.475, 0.04, 0.3, 0.65], "c:display.local_background.0": ["lin", 0.78, 0.04, 0.6, 0.92], "c:display.local_background.1": ["log", 11.0, 0.13, 7.0, 18.0], "c:display.white": ["log", 0.284, 0.12, 0.18, 0.45], "c:display.background_most": ["log", 0.718, 0.12, 0.45, 1.3],
 "c:display.background_wide.0": ["lin", 0.049, 0.03, 0.0, 0.2], "c:gaps.looks": ["log", 0.472, 0.25, 0.2, 1.0], "c:gaps.left": ["lin", 0.0835, 0.03, 0.0, 0.25], "c:beam_fwhm_um": ["lin", 11.5, 0.6, 9.0, 14.0], "c:smooth_px": ["lin", 0.604, 0.06, 0.4, 0.85], "c:noise.0.offset": ["lin", 0.0536, 0.006, 0.03, 0.08], "c:noise.0.scale": ["log", 0.0176, 0.15, 0.01, 0.03],
 "m:wiring.TURNED": ["lin", 0.10, 0.05, 0.0, 0.25],
 "p:side_tree_ring_lumen": ["log", 0.78, 0.17, 0.45, 1.1], "p:line_edge_between_mm": ["log", 0.22, 0.27, 0.10, 0.45], "p:line_edge_lumen": ["lin", 0.09, 0.07, 0.0, 0.3], "p:side_tree_rim_lumen": ["lin", 1.10, 0.10, 0.8, 1.4],
}
json.dump({"eyes": ["6001", "11", "12", "2003", "2006", "2008"], "mend": M, "params": {"halo": 0.8, "margin": 0.2}, "camera": {}, "cameras": 2, "were": {"m:wiring.TURNED": 0.0, "p:side_tree_ring_lumen": 0.916, "p:line_edge_between_mm": 0.17, "p:line_edge_lumen": 0.18, "p:side_tree_rim_lumen": 1.17}, "vary": V}, open("design14.json", "w"), indent=1)
print(len(V), "settings")
