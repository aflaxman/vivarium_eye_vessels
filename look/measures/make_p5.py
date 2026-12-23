import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / "f1.json").read_text())
base.update({"fine_tree_waviness": 0.35, "cam.streak": 0.1, "cam.streak_px": 8.0, "line_left_out": 0.02})
F = "fine_tree_fill_"
vary = {
    F + "long": ["log", 1.35, 0.20, 0.8, 2.3], F + "short": ["log", 0.30, 0.20, 0.18, 0.55], F + "apart": ["log", 0.20, 0.18, 0.12, 0.34],
    F + "same": ["lin", 1.25, 0.15, 1.0, 1.7], F + "every": ["log", 0.28, 0.25, 0.14, 0.55], F + "farthest": ["log", 0.18, 0.12, 0.13, 0.27],
    F + "per_lumen": ["log", 45.0, 0.20, 24.0, 85.0], F + "leave": ["lin", 48.0, 7.0, 30.0, 70.0],
    "fine_tree_every": ["log", 0.28, 0.30, 0.10, 0.75], "fine_tree_every_branch": ["log", 0.12, 0.30, 0.05, 0.35],
    "fine_tree_longest": ["log", 0.27, 0.20, 0.15, 0.48], "fine_tree_power": ["lin", 2.0, 0.3, 1.1, 3.0],
    "fine_tree_uneven": ["lin", 0.30, 0.12, 0.0, 0.8], "fine_tree_leave_long": ["lin", 36.0, 6.0, 20.0, 55.0],
    "fine_tree_leave_short": ["lin", 57.0, 7.0, 35.0, 80.0], "fine_tree_wind": ["lin", 6.0, 1.7, 1.0, 12.0],
    "fine_tree_wind_long": ["lin", 0.38, 0.13, 0.05, 0.9], "fine_tree_room": ["lin", 0.17, 0.08, 0.0, 0.5],
    "clear": ["log", 1.0, 0.18, 0.6, 1.7], "run": ["log", 0.95, 0.25, 0.4, 2.0],
    "fine_tree_law": ["lin", 2.9, 0.3, 2.1, 4.0], "fine_tree_beyond": ["log", 0.070, 0.30, 0.025, 0.18],
    "fine_tree_widest": ["lin", 4.0, 0.6, 2.4, 6.0], "fine_tree_end_lumen": ["lin", 1.08, 0.10, 0.8, 1.4],
    "taper_um": ["lin", 18.0, 3.0, 11.0, 27.0], "taper_um_per_mm": ["lin", 32.0, 6.0, 17.0, 52.0],
    "keep": ["lin", 30.0, 4.0, 22.0, 44.0], "steep_low": ["lin", 1.25, 0.2, 0.9, 2.0], "steep_up": ["lin", 1.45, 0.2, 1.0, 2.1],
    "knee_um": ["log", 32.0, 0.10, 24.0, 42.0], "fine_tree_waviness": ["lin", 0.35, 0.2, 0.0, 1.0],
    "rim_wide": ["log", 0.92, 0.12, 0.7, 1.3], "fine_tree_rim_apart": ["log", 0.18, 0.18, 0.10, 0.30],
    "fine_tree_rim_gap": ["log", 0.34, 0.18, 0.20, 0.60], "fine_tree_rim_taut": ["lin", 0.50, 0.22, 0.0, 1.0],
    "fine_tree_rim_wavy": ["lin", 0.009, 0.003, 0.0, 0.018], "ring_lumen": ["lin", 0.82, 0.10, 0.55, 1.1],
    "line_amount": ["log", 1.0, 0.08, 0.75, 1.3], "line_uneven": ["lin", 0.22, 0.08, 0.0, 0.5],
    "line_edge_wider": ["lin", 0.30, 0.22, -0.3, 1.0], "line_distance_sd": ["lin", 0.27, 0.05, 0.14, 0.45],
    "line_direction_sd_deg": ["lin", 14.0, 4.0, 5.0, 28.0], "line_steer": ["log", 4.0, 0.4, 1.0, 14.0],
    "line_steer_uneven": ["lin", 0.6, 0.22, 0.0, 1.3], "line_level": ["lin", 0.05, 0.14, -0.5, 0.6],
    "line_lean": ["lin", 1.5, 0.5, 0.0, 3.5], "line_lean_mm": ["log", 0.16, 0.35, 0.05, 0.40],
    "line_smooth": ["log", 0.055, 0.28, 0.015, 0.12], "line_wander_deg": ["lin", 8.0, 4.0, 0.0, 24.0],
    "line_wiggle_deg": ["lin", 13.0, 7.0, 0.0, 40.0], "line_edge_level": ["lin", 0.60, 0.22, 0.0, 1.4],
    "line_edge_mm": ["log", 0.095, 0.30, 0.03, 0.25], "line_steer_edge": ["log", 9.0, 0.4, 2.0, 30.0],
    "line_around": ["lin", 0.35, 0.22, 0.0, 1.3], "line_around_mm": ["log", 0.55, 0.30, 0.2, 1.6],
    "sleeve": ["log", 1.35, 0.28, 0.6, 3.0], "line_beyond_uneven": ["lin", 0.42, 0.18, 0.0, 1.0],
    "line_left_out": ["lin", 0.03, 0.025, 0.0, 0.2], "line_join_mm": ["lin", 0.055, 0.013, 0.01, 0.10],
    "line_lumen": ["lin", 1.0, 0.09, 0.7, 1.4], "line_foot": ["lin", 0.10, 0.10, 0.0, 0.6],
    "line_lumen_sd": ["lin", 0.15, 0.05, 0.0, 0.36], "line_waviness": ["lin", 0.17, 0.13, 0.0, 0.8],
    "rise": ["lin", 0.83, 0.10, 0.4, 1.0],
    "dim": ["lin", 0.78, 0.09, 0.35, 1.0], "cam.speckle_cv": ["lin", 0.40, 0.045, 0.2, 0.58],
    "cam.speckle_corr": ["lin", 0.40, 0.08, 0.15, 0.75], "cam.overlap_b": ["log", 0.52, 0.12, 0.30, 0.80],
    "cam.beam_fwhm_um": ["lin", 11.5, 0.6, 9.0, 13.5], "cam.smooth_px": ["lin", 0.48, 0.045, 0.34, 0.68],
    "local_share": ["lin", 0.63, 0.05, 0.45, 0.82], "local_um": ["log", 18.0, 0.12, 12.0, 27.0],
    "cam.display.white": ["log", 0.35, 0.10, 0.25, 0.52], "cam.cap": ["log", 0.90, 0.20, 0.45, 1.8],
    "cam.noise.0.offset": ["lin", 0.026, 0.008, 0.0, 0.055], "cam.noise.0.scale": ["log", 0.027, 0.15, 0.015, 0.05],
    "cam.noise.0.corr_fast_px": ["log", 0.68, 0.14, 0.40, 1.1], "cam.noise.0.corr_slow_px": ["log", 0.55, 0.13, 0.35, 0.9],
    "cam.streak": ["lin", 0.12, 0.05, 0.0, 0.35], "cam.streak_px": ["log", 8.0, 0.30, 3.0, 22.0],
    "flick.looks_0": ["log", 0.80, 0.20, 0.45, 1.7], "flick.left": ["lin", 0.20, 0.07, 0.0, 0.5],
    "flick.sigma_px": ["log", 0.60, 0.12, 0.40, 1.0], "flick.fast_blur": ["lin", 0.050, 0.018, 0.0, 0.12],
}
design = {"base": base, "eyes": ["6001", "2003", "2004", "2005", "2006", "2007", "2008", "11", "12"], "seed": 65, "spread": 1.0,
          "vary": vary}
(HERE / "p5.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
print(len(vary), "settings vary")
