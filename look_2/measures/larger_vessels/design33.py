import json
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
d = json.load(open(f"{L}/design32.json")); v = d["vary"]
def put(n, *q): v[n] = list(q)
def centre(n, x): v[n][1] = x
centre("p:line_edge_level", 0.93); v["p:line_edge_level"][2] = 0.08; put("p:line_rung_mm", "log", 0.06, 0.35, 0.02, 0.3); centre("p:side_tree_ring_lumen", 1.10); put("p:side_tree_ring_broken", "lin", 0.03, 0.04, 0.0, 0.5); centre("p:line_edge_between", 0.072); v["p:line_edge_between"][2] = 0.2
centre("p:line_wiggle_deg", 24.0); centre("p:side_tree_fill_every", 0.95); centre("p:side_tree_fill_farthest", 0.225); centre("p:side_tree_beyond", 0.022)
put("p:line_edge_calm", "lin", 0.70, 0.12, 0.0, 1.0); put("p:line_edge_calm_mm", "log", 0.38, 0.2, 0.1, 0.9); put("p:side_tree_fill_reach", "lin", 0.25, 0.12, 0.0, 1.0); put("p:line_edge_lumen", "lin", 0.20, 0.07, 0.0, 0.6)
d["params"].pop("line_edge_lumen", None); d["draws"] = 33
json.dump(d, open(f"{L}/design33.json", "w"), indent=1); print(len(v), "settings")
