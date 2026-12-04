"""Checks C9, C10, C16 on files: the same tissue in two fields (1.2, rule 2), the reach (6.2: a halo of 1.5 mm), flow."""
import os
import sys

import numpy as np

from netdiff import differ, load, pieces, same_tables

review = os.environ["REVIEW"]
ref = load(review + "/work/ref/p1_eye6001_3mm")
big = (-1.9, -1.9, 1.9, 1.9)

# C9: the 3 mm field built with a halo of 1.5 mm
n, s = load(review + "/work/fields/halo15_eye6001_3mm")
print(f"C9 halo 1.5 mm: {len(s)} pieces (reference {len(ref[1])}); only in the reference / only with the wider halo / other lumen or label, to the last bit:",
      differ(pieces(*ref), pieces(n, s)))

# C10: a field of 1.5 mm at an odd centre, from two fresh processes with other hash seeds, and inside the 3 mm field
a, b = load(review + "/work/fields/small_h0"), load(review + "/work/fields/small_h4242")
print("C10 the small field from two processes (PYTHONHASHSEED 0 and 4242): tables row for row:", same_tables(*a, *b))
cx, cy, half = 0.6137, -0.4051, 0.75 + 0.4
small = (cx - half, cy - half, cx + half, cy + half)
r_small, r_big_in_small = pieces(*a), pieces(*ref, box=small)
print(f"    {len(r_small)} pieces of the small field, {len(r_big_in_small)} pieces of the 3 mm field with the middle in what the small one saves;"
      f" only in the small / only in the large / other lumen or label, to the last bit: {differ(r_small, r_big_in_small)}")

# C16: the 3 mm field with flow solved
n, s = load(review + "/work/fields/flow_eye6001_3mm")
cols = ("a", "b", "radius", "kind", "bed", "role", "unit", "link")
print("C16 flow=True: nodes (x, y, depth) and the columns", cols, "row for row as without flow:", same_tables(*ref, n, s, cols),
      "; pieces with a finite flow:", int(np.isfinite(s["flow"]).sum()), "of", len(s))
