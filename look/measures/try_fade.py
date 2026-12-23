import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
T = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/"
s = json.load(open(T + "t1.json"))
print("dim", s["dim"])
chain.variants(sys.argv[1], s, {"dim": {}, "fade": {"fade": 1.0 - s["dim"]}, "fade5": {"fade": 0.5}}, T + "fd_" + sys.argv[1])
