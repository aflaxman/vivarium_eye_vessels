import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
vary = {
    "own_from_um": ["lin", 20.0, 3.0, 16.0, 28.0], "steep_power_up": ["lin", 1.5, 0.25, 1.0, 2.2],
    "steep_power": ["lin", 1.5, 0.25, 1.0, 2.2], "kink_um": ["lin", 12.0, 4.0, 0.0, 20.0],
    "bend_um": ["lin", 9.0, 4.0, 0.0, 18.0], "self_power": ["lin", 1.7, 0.3, 1.1, 2.6],
    "deg_low": ["lin", 32.0, 7.0, 15.0, 50.0], "deg_high": ["lin", 62.0, 8.0, 40.0, 82.0],
    "self_wind_deg": ["lin", 4.0, 1.5, 0.5, 9.0], "self_law": ["lin", 3.0, 0.4, 2.2, 4.2],
    "self_most_um": ["lin", 26.0, 4.0, 16.0, 34.0], "self_uneven": ["lin", 0.4, 0.2, 0.0, 0.9],
    "thread_um": ["lin", 8.4, 0.7, 6.6, 11.0], "period_sd": ["lin", 0.22, 0.06, 0.10, 0.45],
    "steer_patches": ["lin", 0.4, 0.25, 0.0, 1.1], "between_spread": ["lin", 0.20, 0.06, 0.05, 0.42],
    "way_sd_deg": ["lin", 13.5, 2.5, 7.0, 24.0], "wander_deg": ["lin", 9.0, 4.0, 0.0, 24.0],
    "wiggle_deg": ["lin", 18.0, 7.0, 0.0, 36.0], "lean": ["lin", 1.1, 0.5, 0.0, 2.8],
    "gap_signal": ["lin", 0.40, 0.17, 0.05, 0.95], "dash_low": ["lin", 0.75, 0.12, 0.35, 1.0],
    "join_reach": ["lin", 0.040, 0.014, 0.0, 0.07], "drop_share": ["lin", 0.05, 0.05, 0.0, 0.30],
    "crest_seen": ["lin", -0.15, 0.15, -0.6, 0.5], "signal_patch": ["lin", 0.15, 0.10, 0.0, 0.5],
    "dim": ["lin", 0.5, 0.17, 0.10, 0.9], "signal_until_um": ["lin", 13.0, 2.5, 9.0, 20.0],
    "lumen_spread": ["lin", 0.16, 0.06, 0.0, 0.35], "near_wider": ["lin", 0.75, 0.25, 0.31, 1.4],
    "self_room": ["lin", 0.35, 0.12, 0.0, 0.8], "sleeve_patches": ["lin", 0.4, 0.25, 0.0, 1.0],
    "self_every": ["log", 0.13, 0.30, 0.07, 0.30], "self_every_twig": ["log", 0.075, 0.28, 0.04, 0.18],
    "self_per_um": ["log", 0.027, 0.25, 0.012, 0.05], "self_beyond_mm": ["log", 0.05, 0.35, 0.015, 0.15],
    "between": ["log", 0.0385, 0.07, 0.031, 0.050], "steer": ["log", 5.0, 0.40, 1.2, 11.0],
    "patch_mm": ["log", 0.08, 0.30, 0.035, 0.18], "lean_mm": ["log", 0.055, 0.35, 0.02, 0.16],
    "stroke_mm": ["log", 0.08, 0.35, 0.03, 0.30], "sleeve_by_lumen": ["log", 1.0, 0.30, 0.35, 2.2],
    "sleeve": ["log", 0.025, 0.30, 0.008, 0.055], "arrive_wide": ["log", 1.0, 0.12, 0.8, 1.35],
}
design = {"base": str(HERE.parent / "mine" / "ra_b.json"), "camera": "ca_5", "low": 0.08, "high": 0.32,
          "eyes": ["6001", "2001", "2002", "2003", "2004", "2005"], "seed": 41, "spread": 1.0, "vary": vary}
(HERE / "d1.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
print(len(vary), "settings vary")
