import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / "t4.json").read_text())
at = lambda n: base[n]
vary = {
    # what is drawn of the eye's own vessels, and the lumens
    "keep": ["lin", 27.0, 3.0, 20.0, 38.0], "steep_low": ["lin", 1.45, 0.2, 1.0, 2.1], "steep_up": ["lin", 1.75, 0.2, 1.2, 2.3],
    "knee_um": ["log", 33.0, 0.10, 25.0, 42.0],
    # the branches
    "fine_tree_every": ["log", 0.14, 0.28, 0.07, 0.35], "fine_tree_every_branch": ["log", 0.055, 0.28, 0.03, 0.14],
    "fine_tree_uneven": ["lin", 0.40, 0.15, 0.0, 0.9], "fine_tree_power": ["lin", 1.65, 0.25, 1.0, 2.5],
    "fine_tree_per_lumen": ["log", 32.0, 0.22, 15.0, 55.0], "fine_tree_longest": ["log", 1.15, 0.18, 0.7, 1.7],
    "fine_tree_of_host": ["lin", 0.62, 0.05, 0.45, 0.69],
    "fine_tree_leave_long": ["lin", 30.0, 6.0, 15.0, 50.0], "fine_tree_leave_short": ["lin", 52.0, 8.0, 30.0, 80.0],
    "fine_tree_wind": ["lin", 7.0, 1.7, 2.0, 12.0], "fine_tree_wind_long": ["lin", 0.40, 0.15, 0.1, 0.9],
    "fine_tree_room": ["lin", 0.22, 0.10, 0.0, 0.6], "fine_tree_law": ["lin", 2.8, 0.35, 2.0, 4.0],
    "fine_tree_beyond": ["log", 0.046, 0.35, 0.012, 0.14], "fine_tree_widest": ["lin", 4.8, 0.6, 3.0, 6.5],
    "fine_tree_fork_from": ["log", 0.10, 0.35, 0.05, 0.3], "clear": ["log", 1.10, 0.18, 0.7, 1.7], "run": ["log", 0.9, 0.25, 0.4, 1.7],
    "fine_tree_end_lumen": ["lin", 1.15, 0.12, 0.85, 1.5], "rim_wide": ["log", 0.97, 0.13, 0.75, 1.4],
    "fine_tree_rim_apart": ["log", 0.17, 0.20, 0.10, 0.30], "fine_tree_rim_gap": ["log", 0.33, 0.20, 0.20, 0.6],
    "fine_tree_rim_taut": ["lin", 0.45, 0.25, 0.0, 1.0], "fine_tree_rim_wavy": ["lin", 0.005, 0.003, 0.0, 0.014],
    # the lines
    "line_amount": ["log", 1.0, 0.08, 0.75, 1.3], "line_uneven": ["lin", 0.18, 0.07, 0.0, 0.45],
    "line_edge_wider": ["lin", 0.30, 0.25, -0.3, 1.0], "line_distance_sd": ["lin", 0.23, 0.05, 0.12, 0.42],
    "line_direction_sd_deg": ["lin", 9.5, 2.5, 4.0, 18.0], "line_steer": ["log", 7.0, 0.4, 1.5, 16.0],
    "line_steer_uneven": ["lin", 0.6, 0.25, 0.0, 1.3], "line_level": ["lin", -0.14, 0.15, -0.7, 0.5],
    "line_lean": ["lin", 2.0, 0.6, 0.0, 4.0], "line_lean_mm": ["log", 0.14, 0.4, 0.04, 0.35],
    "line_smooth": ["log", 0.055, 0.3, 0.015, 0.12], "line_wander_deg": ["lin", 10.0, 4.0, 0.0, 24.0],
    "line_wiggle_deg": ["lin", 14.0, 6.0, 0.0, 34.0], "line_edge_level": ["lin", 0.8, 0.25, 0.0, 1.4],
    "line_edge_mm": ["log", 0.11, 0.3, 0.04, 0.25], "line_steer_edge": ["log", 12.0, 0.4, 3.0, 30.0],
    "line_around": ["lin", 0.45, 0.25, 0.0, 1.3], "line_around_mm": ["log", 0.9, 0.3, 0.35, 1.8],
    "sleeve": ["log", 1.5, 0.3, 0.6, 3.0], "line_beyond_uneven": ["lin", 0.35, 0.2, 0.0, 1.0],
    "line_left_out": ["lin", 0.08, 0.05, 0.0, 0.30], "line_join_mm": ["lin", 0.068, 0.014, 0.02, 0.10],
    "line_lumen": ["lin", 0.95, 0.10, 0.7, 1.4], "line_foot": ["lin", 0.32, 0.15, 0.0, 0.8],
    "line_lumen_sd": ["lin", 0.19, 0.06, 0.0, 0.40], "line_waviness": ["lin", 0.25, 0.2, 0.0, 1.0],
    "rise": ["lin", 0.80, 0.12, 0.35, 1.0],
    # the camera
    "dim": ["lin", 0.72, 0.10, 0.3, 0.98], "cam.speckle_cv": ["lin", 0.35, 0.04, 0.2, 0.5],
    "cam.speckle_corr": ["lin", 0.45, 0.08, 0.2, 0.8], "cam.overlap_b": ["log", 0.54, 0.12, 0.32, 0.80],
    "cam.beam_fwhm_um": ["lin", 10.8, 0.6, 8.5, 12.8], "cam.smooth_px": ["lin", 0.48, 0.045, 0.36, 0.68],
    "local_share": ["lin", 0.62, 0.05, 0.45, 0.80], "local_um": ["log", 15.8, 0.10, 11.5, 23.0],
    "cam.display.white": ["log", 0.39, 0.10, 0.28, 0.55], "cam.cap": ["log", 0.75, 0.20, 0.4, 1.6],
    "cam.noise.0.offset": ["lin", 0.033, 0.006, 0.01, 0.06], "cam.noise.0.scale": ["log", 0.027, 0.13, 0.016, 0.045],
    "cam.noise.0.corr_fast_px": ["log", 0.79, 0.10, 0.55, 1.1], "cam.noise.0.corr_slow_px": ["log", 0.63, 0.10, 0.45, 0.9],
    "flick.looks_0": ["log", 0.80, 0.20, 0.45, 1.6], "flick.left": ["lin", 0.20, 0.07, 0.0, 0.5],
    "flick.sigma_px": ["log", 0.66, 0.12, 0.45, 1.0], "flick.fast_blur": ["lin", 0.045, 0.018, 0.0, 0.12],
}
design = {"base": base, "eyes": ["6001", "2003", "2004", "2005", "2006", "2007", "2008", "11", "12"], "seed": 63, "spread": 1.0,
          "vary": vary}
(HERE / "p3.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
print(len(vary), "settings vary")
