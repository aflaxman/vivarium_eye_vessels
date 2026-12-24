import json
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
d = json.load(open(f"{L}/design31.json")); v = d["vary"]
def put(n, *q): v[n] = list(q)
put("p:side_tree_keep_um", "lin", 30.0, 3.0, 22.0, 42.0); put("p:side_tree_taper_um.0", "lin", 23.0, 1.5, 17.0, 30.0); put("p:side_tree_taper_um.1", "log", 26.0, 0.25, 10.0, 60.0)
put("p:side_tree_beyond", "log", 0.024, 0.25, 0.008, 0.05); put("p:side_tree_widest", "lin", 6.2, 0.7, 4.0, 9.0); put("p:side_tree_fill_every", "log", 0.75, 0.18, 0.4, 1.3); put("p:side_tree_fill_farthest", "log", 0.20, 0.1, 0.15, 0.28)
put("p:side_tree_longest", "log", 0.38, 0.18, 0.2, 0.6); put("p:side_tree_power", "lin", 1.4, 0.25, 0.6, 2.4); put("p:side_tree_every", "log", 0.21, 0.2, 0.11, 0.45); put("p:side_tree_every_branch", "log", 0.29, 0.18, 0.15, 0.6); put("p:side_tree_leave_long", "lin", 38.0, 6.0, 22.0, 60.0)
put("p:side_tree_ring_lumen", "lin", 1.05, 0.08, 0.8, 1.5); put("p:side_tree_ring_broken", "lin", 0.08, 0.07, 0.0, 0.5); put("p:line_edge_level", "lin", 0.80, 0.15, 0.0, 1.0); put("p:line_edge_between", "log", 0.095, 0.25, 0.04, 0.195); put("p:line_edge_between_mm", "log", 0.17, 0.25, 0.05, 0.5); put("p:line_steer_edge", *v["p:line_steer_edge"]); v["p:line_steer_edge"][1] = 7.0; put("p:line_edge_mm", "log", 0.14, 0.2, 0.05, 0.3); put("p:line_rung_mm", "log", 0.14, 0.3, 0.04, 0.35); put("p:line_join_share", "lin", 0.55, 0.15, 0.0, 1.0)
d["params"].pop("line_edge_mm", None); d["params"].update({"side_tree_shortest": 0.08, "side_tree_leave_short": 52.0, "side_tree_fork_deg_low": 11.0, "side_tree_fork_deg_high": 28.0, "side_tree_fork_from": 0.12, "line_edge_contrast": 0.5}); d["draws"] = 32
json.dump(d, open(f"{L}/design32.json", "w"), indent=1); print(len(v), "settings")
R = {"r0": {}, "r1": {"p:side_tree_ring_lumen": 1.25, "p:side_tree_ring_broken": 0.0}, "r2": {"p:line_edge_level": 1.0, "p:line_steer_edge": 10.0}, "r3": {"p:line_edge_level": 1.0, "p:line_steer_edge": 10.0, "p:line_rung_mm": 0.06}, "r4": {"p:line_edge_between": 0.06}, "r5": {"p:line_edge_between": 0.14}, "r6": {"p:side_tree_every": 0.32, "p:side_tree_every_branch": 0.42}, "r7": {"p:line_amount": 0.9}}
json.dump(R, open("/dev/shm/look2/r32.json", "w"))
