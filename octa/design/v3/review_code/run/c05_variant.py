"""Build the 3 mm field of eye 6001 with a variant module first on the path and say how it differs from the delivered network.
usage: c05_variant.py NAME (the folder under work/variants)"""
import os
import sys
import time
from pathlib import Path

review = Path(os.environ["REVIEW"])
sys.path.insert(0, str(review / "work" / "variants" / sys.argv[1]))
import grow

grow.CACHE = review / "work" / "cache"
import assemble as A
import bedgrow
import sprout
from netdiff import differ, load, pieces, same_tables

print("sprout from", Path(sprout.__file__).parent.name, "; bedgrow from", Path(bedgrow.__file__).parent.name)
ref_n, ref_s = load(str(review / "work/ref/p1_eye6001_3mm"))
t0 = time.time()
res = A.make(6001, (0.0, 0.0), 3.0, 0.4)
n, s = res["nodes"], res["segments"]
print(f"variant {sys.argv[1]}: {len(s)} pieces, {len(n)} nodes ({time.time() - t0:.0f} s); the reference has {len(ref_s)} and {len(ref_n)}")
print("   the delivered tables row for row:", same_tables(ref_n, ref_s, n, s))
r0, r1 = pieces(ref_n, ref_s), pieces(n, s)
print("   pieces only in the reference / only in the variant / same ends but another lumen or label:", differ(r0, r1))
for bed in range(5):
    print(f"      bed label {bed}: only in the reference / only in the variant / other lumen or label: {differ(r0[r0[:, 8] == bed], r1[r1[:, 8] == bed])}")
if len(sys.argv) > 2:  # roles of the variant's pieces that the reference lacks
    import numpy as np
    print("   length of the grown beds (mm, beds 1 2 3) reference:", [round(float(np.sqrt(((r0[r0[:, 8] == k][:, :3] - r0[r0[:, 8] == k][:, 3:6]) ** 2).sum(1)).sum()), 2) for k in (1, 2, 3)],
          "variant:", [round(float(np.sqrt(((r1[r1[:, 8] == k][:, :3] - r1[r1[:, 8] == k][:, 3:6]) ** 2).sum(1)).sum()), 2) for k in (1, 2, 3)])
