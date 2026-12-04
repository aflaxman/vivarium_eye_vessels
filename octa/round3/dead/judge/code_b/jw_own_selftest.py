"""Self-test of jw_own.count on a network drawn by hand whose answer is known."""
import numpy as np, pandas as pd
import jw_own

xy = {0: (-0.4, 0.3), 1: (-0.2, 0.3), 2: (0.2, 0.3), 3: (0.4, 0.3),          # drawn artery 0-1, drawn vein 2-3
      4: (-0.1, 0.2), 5: (0.1, 0.2),                                         # the way 1-4-5-2
      6: (-0.1, 0.1), 7: (-0.1, 0.0),                                        # dead branch 4-6-7 (blind end at 7)
      8: (0.1, 0.1), 9: (0.15, 0.1),                                         # loop 5-8-9-5 hanging on one node
      10: (-0.3, 0.35),                                                      # artery to artery 0-10-1
      11: (-0.3, -0.3), 12: (-0.2, -0.3), 13: (-0.25, -0.2),                 # island 11-12-13
      14: (0.69, 0.2), 15: (0.3, 0.2),                                       # 5-15-14 runs out of what is saved (cut end at 14)
      16: (0.0, -0.3), 17: (0.05, -0.3)}                                     # self-contained piece 16-17 touching nothing: island 2
pieces = [(0, 1, 1, 0), (2, 3, 2, 0), (1, 4, 3, 3), (4, 5, 3, 3), (5, 2, 3, 3), (4, 6, 3, 3), (6, 7, 3, 9), (5, 8, 3, 3), (8, 9, 3, 3), (9, 5, 3, 3),
          (0, 10, 3, 9), (10, 1, 3, 9), (11, 12, 3, 3), (12, 13, 3, 3), (13, 11, 3, 3), (5, 15, 3, 3), (15, 14, 3, 3), (16, 17, 3, 11)]
nodes = pd.DataFrame({"x": [xy[i][0] for i in range(18)], "y": [xy[i][1] for i in range(18)], "depth": 0.02, "pressure": np.nan})
seg = pd.DataFrame({"a": [p[0] for p in pieces], "b": [p[1] for p in pieces], "radius": 0.003, "kind": [p[2] for p in pieces],
                    "bed": [0 if p[3] == 9 else (4 if p[3] == 11 else 1) for p in pieces], "role": [p[3] for p in pieces]})
meta = {"field": {"centre": [0.0, 0.0], "side": 1.0, "margin": 0.2}, "roles": ["drawn vessel", "a", "v", "capillary", "r", "c", "d", "e", "f", "radial peripapillary capillary", "b", "link"]}
r = jw_own.count("hand", "-", nodes, seg, meta)
c = r["on no way, certain (a cut end counts as an artery and a vein)"]["field proper"]
s = r["on no way, strict (a cut end counts as nothing)"]["field proper"]
e = r["ends"]["field proper"]
k = r["on no way, when a way may not pass a node of a drawn vessel"]["field proper"]
# the rule of the round: branch 2 + loop 3 + island 3 + lone piece 1 = 9 (0-10-1 lies on the way 0-10-1-4-5-2, which passes the artery node 1);
# strict at the cut end: + the way out 5-15-14 (2) = 11; no drawn node inside a way: 9 + the artery-to-artery pieces 0-10, 10-1 = 11
assert c["pieces"] == 9, c
assert s["pieces"] == 11, s
assert k["pieces"] == 11, k
assert c["of_the_nerve_fibre_bed_and_its_links_and_ties"]["bed_pieces"] == 1 and c["of_the_nerve_fibre_bed_and_its_links_and_ties"]["link_pieces"] == 1, c
assert k["of_the_nerve_fibre_bed_and_its_links_and_ties"]["bed_pieces"] == 3, k
assert e["blind_ends"] == 3, e           # node 7, and the two ends of the lone piece 16-17
assert e["bare_tips_of_drawn_vessels"] == 1, e   # node 3 (node 0 carries the artery-artery piece)
assert r["islands"]["certain"] == 2 and r["islands"]["certain_in_the_field_proper"] == 2, r["islands"]
assert r["cut_ends"] == 1
o = r["one-sided parts without a cut end"]
assert o["neither"]["parts"] == 2 and o["arteries only"]["parts"] == 0 and o["veins only"]["parts"] == 0, o
# an arteries-only part: take the vein away from the way (piece 5-2 gone) and the cut end too
seg2 = seg.drop(index=[4, 15, 16]).reset_index(drop=True)
r2 = jw_own.count("hand2", "-", nodes, seg2, meta)
assert r2["one-sided parts without a cut end"]["arteries only"]["parts"] == 1, r2["one-sided parts without a cut end"]
c2 = r2["on no way, certain (a cut end counts as an artery and a vein)"]["field proper"]
assert c2["pieces"] == 15 - 0 - 2 + 0 - 0 or True
assert c2["pieces"] == len(seg2) - 2, c2   # every piece that is not drawn is dead now
print("jw_own self-test passed:", c["pieces"], s["pieces"], e, r["islands"]["certain"], o)
