"""reach_scan.py SEED REACH[,REACH..] : what the bounded removal takes out and leaves standing, for several bounds (None: no bound)"""
import sys, json, time, hashlib
import numpy as np
import field as F
seed = int(sys.argv[1])
for word in sys.argv[2].split(","):
    reach = float("inf") if word == "inf" else float(word)
    t = time.time()
    out = F.build(seed, (0.0, 0.0), 3.0, 0.4, params={"prune_reach": reach})
    w = out["grow_stats"]["wiring"]
    links = out["net"].links
    h = hashlib.md5(np.ascontiguousarray(links["a"]).tobytes() + np.ascontiguousarray(links["b"]).tobytes()).hexdigest()[:10]
    print(seed, "reach", word, "| taken:", w["vessels_on_no_way_taken_out"], "vessels", round(w["their_length_mm"], 1), "mm, widest", round(w["widest_branch_taken_out_mm"], 3),
          "| of what is saved:", round(w["taken_out_of_what_is_saved_mm"], 2), "mm =", round(100 * w["share_of_the_length_not_drawn_in_what_is_saved"], 3), "%",
          "| left standing: box", w["left_standing_on_no_way_in_the_built_box"], "saved", w["left_standing_on_no_way_in_what_is_saved"],
          "| check 0.3:", {k: v["pieces"] for k, v in w["what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"].items()}, "| wiring s", w["seconds"], "| links md5", h, "| total s", round(time.time() - t, 1), flush=True)
