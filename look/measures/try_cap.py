import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
T = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/"
s = json.load(open(T + "h1.json"))
s["line_edge_wider"] = 0.05
s["line_edge_mm"] = 0.12
s["line_steer_edge"] = 16.0
json.dump(s, open(T + "h2.json", "w"))
chain.variants(sys.argv[1], s, {"plain": {}, "cap45": {"cam.cap": 0.45}, "cap45w": {"cam.cap": 0.45, "cam.display.white": 0.56}, "cap35": {"cam.cap": 0.35, "cam.display.white": 0.56}}, T + "h2_" + sys.argv[1])
