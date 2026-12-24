"""The design of the second deep search: hubs with small trees and lines between them. Writes deep_design2.json."""
import json
V = {
 "h:arms": ["lin", 8.5, 1.5, 4.0, 13.0], "h:long": ["log", 0.27, 0.18, 0.15, 0.5], "h:trunks": ["lin", 0.45, 0.2, 0.0, 1.0], "h:clear": ["log", 0.027, 0.15, 0.018, 0.045], "h:wander": ["lin", 8.0, 2.5, 2.0, 18.0], "h:second": ["lin", 0.6, 0.2, 0.0, 1.0], "h:thin": ["lin", 0.98, 0.07, 0.7, 1.3], "h:more": ["lin", 0.45, 0.13, 0.0, 1.0], "h:trunk_lumen": ["lin", 1.7, 0.2, 1.1, 2.5],
 "length": ["lin", 24.0, 2.5, 15.0, 34.0], "uneven": ["lin", 0.16, 0.07, 0.0, 0.5], "distance_sd": ["log", 0.36, 0.15, 0.25, 0.6], "level": ["lin", 0.30, 0.12, 0.0, 0.8], "steer": ["log", 2.5, 0.3, 1.0, 8.0], "steer_wall": ["lin", 2.0, 0.8, 0.0, 5.0], "steer_wall_mm": ["log", 0.10, 0.25, 0.04, 0.3], "smooth": ["log", 0.09, 0.3, 0.03, 0.2],
 "wander_deg": ["lin", 21.0, 6.0, 5.0, 45.0], "wander_long": ["log", 0.6, 0.25, 0.3, 1.2], "wiggle_deg": ["lin", 25.0, 5.0, 8.0, 45.0], "around": ["lin", 0.25, 0.15, 0.0, 1.0], "edge_level": ["lin", 0.12, 0.08, 0.0, 0.5], "left_out": ["lin", 0.03, 0.02, 0.0, 0.15], "join_share": ["lin", 0.7, 0.18, 0.0, 1.0], "join_mm": ["log", 0.055, 0.2, 0.03, 0.09],
 "lumen": ["lin", 0.93, 0.07, 0.7, 1.2], "lumen_sd": ["lin", 0.20, 0.08, 0.0, 0.5], "lean": ["log", 1.0, 0.35, 0.3, 3.0], "lean_mm": ["log", 0.06, 0.25, 0.03, 0.12], "share": ["lin", 0.85, 0.15, 0.3, 1.0],
 "c:top": ["lin", 14.5, 2.0, 6.0, 24.0], "c:gain": ["lin", 1.0, 0.06, 0.75, 1.3], "c:offset": ["lin", 0.012, 0.008, 0.0, 0.04], "c:scale": ["lin", 0.040, 0.005, 0.02, 0.06], "dip_um": ["lin", 4.5, 2.0, 0.0, 11.0]}
json.dump({"eyes": [102, 106, 110, 114, 119, 124], "vary": V}, open("deep_design2.json", "w"), indent=1); print(len(V), "settings")
