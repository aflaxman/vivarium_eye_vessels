"""Part 3 on one bed with more widths: for every square the widest that is not enough.

part3_wide.py NAME ROOM SIDE WIDTH ...: a file of out/, how much bed every square has to have
about it, the side of a square and the widths about it (mm)."""
import json
import sys
import time

import fields_of as f
from part3 import summary, trial

name, room, side = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
widths = tuple(map(float, sys.argv[4:]))
start = time.time()
rows, what = trial(name, sides=(side,), room=room, about=widths)
json.dump(dict(rows=rows, **what), open(f"{f.HERE}/part3_wide_{name}_{side:g}.json", "w"))
print(f"{name}: {what['pieces']} pieces, {what['feet']} feet, squares with {room} mm of bed about them ({time.time() - start:.0f} s)")
print(summary(rows, name))
last = {}
for r in rows:
    if r["others"]:
        last[r["x"], r["y"]] = (r["about"], r["by"], r["others"], r["at"])
worst = sorted(last.items(), key=lambda kv: (-kv[1][0], -kv[1][1]))[:15]
print("the squares that need the most: (x, y), the widest that is not enough, by how much, pieces, the place")
for k, v in worst:
    print("  ", k, v[0], f"{100 * v[1]:.3g} %", v[2], [round(u, 3) for u in v[3]])
