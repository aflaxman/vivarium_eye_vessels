import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / "best_p1b.json").read_text())
base.update({"layer.rise_svp": [0.75, 60.0, 0.0], "foveal_dip": [0.0, 0.03, 0.27, 0.75], "flicker": 0})
vary = {
    "keep": ["lin", 18.0, 2.0, 13.0, 25.0], "steep_low": ["lin", 1.40, 0.2, 1.0, 2.1], "steep_up": ["lin", 1.45, 0.25, 1.0, 2.2],
    "fine_tree_every": ["log", 0.115, 0.28, 0.06, 0.30], "fine_tree_every_branch": ["log", 0.057, 0.28, 0.03, 0.14],
    "fine_tree_uneven": ["lin", 0.33, 0.18, 0.0, 0.9], "fine_tree_power": ["lin", 1.9, 0.3, 1.1, 2.8],
    "fine_tree_per_lumen": ["log", 25.0, 0.25, 12.0, 50.0], "fine_tree_leave_long": ["lin", 24.0, 6.0, 8.0, 45.0],
    "fine_tree_leave_short": ["lin", 54.0, 8.0, 30.0, 80.0], "fine_tree_wind": ["lin", 6.5, 1.7, 1.0, 12.0],
    "fine_tree_room": ["lin", 0.27, 0.13, 0.0, 0.8], "fine_tree_law": ["lin", 2.9, 0.4, 2.0, 4.2],
    "fine_tree_beyond": ["log", 0.036, 0.35, 0.010, 0.12], "fine_tree_widest": ["lin", 3.7, 0.6, 2.2, 5.2],
    "fine_tree_fork_from": ["log", 0.10, 0.4, 0.05, 0.4], "clear": ["log", 1.0, 0.2, 0.6, 1.6], "run": ["log", 0.75, 0.3, 0.35, 1.6],
    "fine_tree_end_lumen": ["lin", 1.1, 0.1, 0.8, 1.4], "rim_wide": ["log", 1.05, 0.15, 0.75, 1.5],
    "fine_tree_rim_ends": ["log", 0.50, 0.3, 0.25, 1.1], "fine_tree_rim_apart": ["log", 0.17, 0.25, 0.08, 0.32],
    "fine_tree_rim_gap": ["log", 0.50, 0.25, 0.25, 1.0], "fine_tree_rim_taut": ["lin", 0.6, 0.25, 0.0, 1.0],
    "fine_tree_rim_wavy": ["lin", 0.006, 0.003, 0.0, 0.014],
    "line_amount": ["log", 1.0, 0.08, 0.75, 1.3], "line_uneven": ["lin", 0.20, 0.07, 0.0, 0.45],
    "line_edge_wider": ["lin", 0.15, 0.25, -0.4, 1.0], "line_distance_sd": ["lin", 0.222, 0.05, 0.12, 0.42],
    "line_direction_sd_deg": ["lin", 9.0, 2.0, 4.0, 16.0], "line_steer": ["log", 7.0, 0.4, 1.5, 16.0],
    "line_steer_uneven": ["lin", 0.55, 0.25, 0.0, 1.2], "line_level": ["lin", -0.18, 0.15, -0.7, 0.5],
    "line_lean": ["lin", 2.0, 0.6, 0.0, 4.0], "line_lean_mm": ["log", 0.096, 0.4, 0.03, 0.3],
    "line_smooth": ["log", 0.055, 0.3, 0.015, 0.12], "line_wander_deg": ["lin", 8.5, 4.0, 0.0, 24.0],
    "line_wiggle_deg": ["lin", 17.0, 7.0, 0.0, 36.0], "line_edge_level": ["lin", 0.75, 0.25, 0.0, 1.4],
    "line_edge_mm": ["log", 0.10, 0.3, 0.04, 0.25], "line_steer_edge": ["log", 12.0, 0.4, 3.0, 30.0],
    "line_around": ["lin", 0.35, 0.25, 0.0, 1.3], "line_around_mm": ["log", 0.8, 0.3, 0.35, 1.8],
    "sleeve": ["log", 1.5, 0.3, 0.6, 3.0], "line_beyond_uneven": ["lin", 0.45, 0.2, 0.0, 1.0],
    "line_left_out": ["lin", 0.085, 0.05, 0.0, 0.30], "line_join_mm": ["lin", 0.063, 0.014, 0.02, 0.10],
    "line_lumen": ["lin", 0.93, 0.10, 0.7, 1.4], "line_foot": ["lin", 0.27, 0.15, 0.0, 0.8],
    "line_lumen_sd": ["lin", 0.17, 0.06, 0.0, 0.36], "line_waviness": ["lin", 0.3, 0.2, 0.0, 1.0],
    "rise": ["lin", 0.75, 0.15, 0.35, 1.0],
    "dim": ["lin", 0.66, 0.15, 0.15, 0.95],
    "cam.speckle_cv": ["lin", 0.34, 0.05, 0.18, 0.5], "cam.speckle_corr": ["lin", 0.43, 0.10, 0.2, 0.8],
    "cam.overlap_b": ["log", 0.47, 0.15, 0.28, 0.75], "cam.beam_fwhm_um": ["lin", 9.8, 0.6, 7.8, 11.6],
    "cam.smooth_px": ["lin", 0.57, 0.05, 0.42, 0.78], "local_share": ["lin", 0.66, 0.05, 0.5, 0.85],
    "local_um": ["log", 17.5, 0.12, 12.0, 28.0], "cam.display.white": ["log", 0.53, 0.10, 0.38, 0.75],
    "cam.cap": ["log", 0.65, 0.25, 0.30, 1.6],
    "cam.noise.0.offset": ["lin", 0.053, 0.008, 0.02, 0.09], "cam.noise.0.scale": ["log", 0.033, 0.15, 0.018, 0.06],
    "noise_corr": ["log", 0.92, 0.15, 0.6, 1.4], "flicker": ["01", 0.0, 1.0, 0.0, 1.0],
}
design = {"base": base, "eyes": ["6001", "2003", "2004", "2005", "2006", "2007", "2008", "11", "12"], "seed": 62, "spread": 1.0,
          "vary": vary}
(HERE / "p2.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
print(len(vary), "settings vary")
