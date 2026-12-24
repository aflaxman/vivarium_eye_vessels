"""The design of the search over the deep bed in lines and its picture: writes deep_design.json."""
import json
V = {
 "length": ["lin", 29.0, 3.0, 20.0, 40.0], "uneven": ["lin", 0.38, 0.10, 0.1, 0.8], "distance_sd": ["log", 0.40, 0.18, 0.25, 0.7], "level": ["lin", 0.35, 0.12, 0.0, 0.9],
 "steer": ["log", 3.0, 0.35, 1.0, 9.0], "steer_uneven": ["lin", 0.6, 0.15, 0.1, 1.2], "steer_wall": ["lin", 2.0, 0.8, 0.0, 5.0], "steer_wall_mm": ["log", 0.15, 0.3, 0.05, 0.4], "smooth": ["log", 0.08, 0.3, 0.03, 0.2],
 "wander_deg": ["lin", 24.0, 7.0, 5.0, 50.0], "wander_long": ["log", 0.6, 0.25, 0.3, 1.2], "wiggle_deg": ["lin", 27.0, 6.0, 8.0, 45.0], "around": ["lin", 0.4, 0.2, 0.0, 1.2], "edge_level": ["lin", 0.15, 0.10, 0.0, 0.5],
 "left_out": ["lin", 0.05, 0.03, 0.0, 0.2], "join_share": ["lin", 0.45, 0.2, 0.0, 1.0], "join_mm": ["log", 0.05, 0.2, 0.025, 0.09], "lumen": ["lin", 0.98, 0.07, 0.7, 1.3], "lumen_sd": ["lin", 0.22, 0.09, 0.0, 0.5], "share": ["lin", 0.75, 0.18, 0.25, 1.0], "foot": ["lin", 0.0045, 0.0009, 0.0025, 0.008],
 "c:top": ["lin", 16.0, 2.5, 6.0, 26.0], "c:gain": ["lin", 1.0, 0.07, 0.7, 1.35], "c:offset": ["lin", 0.018, 0.008, 0.0, 0.05], "c:scale": ["lin", 0.038, 0.005, 0.02, 0.06], "dip_um": ["lin", 4.0, 2.0, 0.0, 10.0]}
json.dump({"eyes": [102, 106, 110, 114, 119, 124], "vary": V}, open("deep_design.json", "w"), indent=1); print(len(V), "settings")
