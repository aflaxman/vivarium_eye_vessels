import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / "s0c.json").read_text())
base["flicker"] = 0
vary = {
    # the vessels of the engine
    "keep": ["lin", 17.5, 2.5, 13.0, 26.0], "steep_low": ["lin", 1.35, 0.25, 1.0, 2.1], "steep_up": ["lin", 1.5, 0.3, 1.0, 2.3],
    # the fine trees
    "fine_tree_every": ["log", 0.15, 0.30, 0.07, 0.35], "fine_tree_every_branch": ["log", 0.062, 0.28, 0.035, 0.16],
    "fine_tree_uneven": ["lin", 0.42, 0.2, 0.0, 0.9], "fine_tree_power": ["lin", 1.8, 0.35, 1.1, 2.8],
    "fine_tree_per_lumen": ["log", 26.0, 0.25, 12.0, 50.0], "fine_tree_leave_long": ["lin", 31.0, 7.0, 15.0, 50.0],
    "fine_tree_leave_short": ["lin", 62.0, 8.0, 40.0, 82.0], "fine_tree_wind": ["lin", 5.0, 1.7, 0.5, 10.0],
    "fine_tree_room": ["lin", 0.30, 0.13, 0.0, 0.8], "fine_tree_law": ["lin", 2.8, 0.4, 2.0, 4.2],
    "fine_tree_beyond": ["log", 0.055, 0.35, 0.015, 0.16], "fine_tree_widest": ["lin", 3.6, 0.6, 2.2, 5.0],
    "fine_tree_fork_from": ["log", 0.10, 0.4, 0.05, 0.4], "clear": ["log", 1.0, 0.2, 0.6, 1.6], "run": ["log", 1.0, 0.3, 0.5, 2.0],
    "fine_tree_end_lumen": ["lin", 1.05, 0.1, 0.8, 1.4], "rim_wide": ["log", 1.0, 0.15, 0.75, 1.5],
    "fine_tree_rim_ends": ["log", 0.65, 0.3, 0.3, 1.2], "fine_tree_rim_apart": ["log", 0.16, 0.25, 0.08, 0.3],
    "fine_tree_rim_gap": ["log", 0.45, 0.25, 0.22, 0.9],
    # the lines
    "line_amount": ["log", 0.95, 0.08, 0.72, 1.25], "line_uneven": ["lin", 0.19, 0.07, 0.0, 0.45],
    "line_edge_wider": ["lin", 0.8, 0.3, 0.0, 1.8], "line_distance_sd": ["lin", 0.23, 0.05, 0.12, 0.42],
    "line_direction_sd_deg": ["lin", 11.5, 2.2, 6.0, 20.0], "line_steer": ["log", 6.0, 0.4, 1.5, 14.0],
    "line_steer_uneven": ["lin", 0.4, 0.2, 0.0, 1.0], "line_level": ["lin", -0.3, 0.15, -0.8, 0.4],
    "line_lean": ["lin", 1.9, 0.6, 0.0, 3.8], "line_lean_mm": ["log", 0.10, 0.4, 0.03, 0.3],
    "line_smooth": ["log", 0.035, 0.35, 0.012, 0.09], "line_wander_deg": ["lin", 9.0, 4.0, 0.0, 24.0],
    "line_wiggle_deg": ["lin", 16.0, 7.0, 0.0, 34.0], "line_edge_level": ["lin", 0.55, 0.2, 0.0, 1.1],
    "sleeve": ["log", 1.0, 0.35, 0.3, 2.4], "line_beyond_uneven": ["lin", 0.3, 0.2, 0.0, 0.9],
    "line_left_out": ["lin", 0.07, 0.05, 0.0, 0.28], "line_join_mm": ["lin", 0.052, 0.014, 0.0, 0.085],
    "line_lumen": ["lin", 1.08, 0.12, 0.75, 1.5], "line_foot": ["lin", 0.42, 0.18, 0.0, 1.0],
    "line_lumen_sd": ["lin", 0.14, 0.05, 0.0, 0.32], "line_waviness": ["lin", 0.3, 0.2, 0.0, 1.0],
    # the deeper beds and the camera
    "dim": ["lin", 0.55, 0.17, 0.10, 0.95],
    "cam.speckle_cv": ["lin", 0.31, 0.05, 0.15, 0.5], "cam.speckle_corr": ["lin", 0.45, 0.10, 0.2, 0.8],
    "cam.overlap_b": ["log", 0.42, 0.15, 0.25, 0.7], "cam.beam_fwhm_um": ["lin", 9.3, 0.6, 7.6, 11.5],
    "cam.smooth_px": ["lin", 0.55, 0.05, 0.40, 0.75], "local_share": ["lin", 0.67, 0.05, 0.5, 0.85],
    "local_um": ["log", 20.0, 0.12, 14.0, 30.0], "cam.display.white": ["log", 0.49, 0.08, 0.38, 0.65],
    "cam.noise.0.offset": ["lin", 0.05, 0.008, 0.02, 0.08], "cam.noise.0.scale": ["log", 0.036, 0.15, 0.02, 0.06],
    "noise_corr": ["log", 1.0, 0.15, 0.65, 1.5],
}
design = {"base": base, "eyes": ["6001", "2001", "2002", "2003", "2004", "2005", "2006", "2007", "2008"], "seed": 61, "spread": 1.0,
          "vary": vary}
(HERE / "p1.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
print(len(vary), "settings vary")
