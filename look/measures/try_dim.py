import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
T = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/"
s = json.load(open(T + "best_p1b.json"))
s.update({"layer.rise_svp": [0.75, 60.0, 0.0], "foveal_dip": [0.0, 0.03, 0.27, 0.75], "fine_tree_rim_gap": 0.5, "line_edge_wider": 0.1,
          "line_edge_mm": 0.10, "line_steer_edge": 14.0, "line_around": 0.4, "cam.cap": 0.65, "steep_up": 1.45, "keep": 18.0})
json.dump(s, open(T + "h3.json", "w"))
chain.variants(sys.argv[1], s, {"d68": {"dim": 0.68}, "d40": {"dim": 0.40}, "d15": {"dim": 0.15}, "d40f": {"dim": 0.40, "flicker": 1}, "d68f": {"dim": 0.68, "flicker": 1}},
               T + "h3_" + sys.argv[1])
