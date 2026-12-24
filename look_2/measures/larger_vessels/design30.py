import json
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
d = json.load(open(f"{L}/design23.json")); za = json.load(open(f"{L}/za.json"))["za"]; V = d["vary"]
keep = ["p:line_amount", "p:line_uneven", "p:line_distance_sd", "p:line_level", "p:line_direction_sd_deg", "p:line_steer", "p:line_steer_wall", "p:line_lean", "p:line_wander_deg", "p:line_wiggle_deg", "p:line_join_share", "p:line_beyond_artery", "p:line_beyond_vein", "p:line_lumen", "p:line_lumen_sd", "p:line_edge_between", "p:line_edge_between_mm", "p:line_edge_level", "p:line_steer_edge", "p:side_tree_every", "p:side_tree_fill_every", "p:side_tree_fill_farthest", "p:side_tree_rim_gap", "p:side_tree_ring_broken", "p:side_tree_ring_lumen", "p:side_tree_taper_um.0", "p:side_tree_taper_um.1", "p:side_tree_zone_rise_um", "p:side_tree_power"] + [n for n in V if n.startswith("c:") and n != "c:border"]
vary = {n: [V[n][0], za[n], *V[n][2:]] for n in keep}
vary["p:side_tree_taper_um.1"][1] = 30.0
new = {"p:side_tree_keep_um": ["lin", 30.0, 3.0, 22.0, 42.0], "p:side_tree_fill_leave": ["lin", 70.0, 7.0, 45.0, 88.0], "p:side_tree_fill_long": ["log", 1.6, 0.2, 0.8, 2.6], "p:side_tree_fill_apart": ["log", 0.24, 0.15, 0.14, 0.38], "p:side_tree_beyond": ["log", 0.0155, 0.25, 0.006, 0.04], "p:side_tree_widest": ["lin", 7.0, 0.7, 4.5, 9.5], "p:side_tree_longest": ["log", 0.28, 0.18, 0.15, 0.45], "p:side_tree_every_branch": ["log", 0.38, 0.18, 0.2, 0.7], "p:side_tree_leave_long": ["lin", 46.0, 7.0, 25.0, 66.0], "p:side_tree_end_twin": ["lin", 0.17, 0.035, 0.05, 0.3], "p:side_tree_zone_um": ["lin", 11.0, 1.5, 7.0, 18.0], "p:side_tree_rim_ends": ["log", 0.5, 0.3, 0.15, 1.4], "p:side_tree_rim_lumen_out": ["log", 1.7, 0.15, 1.1, 2.6], "e:others": ["lin", 0.72, 0.18, 0.0, 1.3], "e:other_wide": ["log", 0.42, 0.15, 0.25, 0.65]}
vary.update(new); fixed = {n[2:]: v for n, v in za.items() if n.startswith("p:") and n not in vary and "." not in n}
params = {**d["params"], **fixed, "halo": 1.5, "side_tree_aim_deg": 0.0, "line_uneven_lengths": None, "line_wiggle_lengths": None}; s = {n: v for n, v in za.items() if n.startswith("s:")}
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_e"); sys.path.insert(0, os.environ["LOOK2_SRC"])
from vivarium_eye_vessels.retina import bed_params as bp
for n, v in s.items(): params[n[2:]] = [v * q for q in bp.PARAMS[n[2:]]]
design = {"eyes": d["eyes"], "params": params, "camera": {**d.get("camera", {}), "border": za["c:border"]}, "trial": {"t:outer": 0.08, "e:every": 0.9}, "draws": 30, "cameras": 1, "vary": vary}
json.dump(design, open(f"{L}/design30.json", "w"), indent=1); print(len(vary), "settings;", {k: v for k, v in params.items()}, design["camera"])
