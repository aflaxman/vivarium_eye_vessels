"""Where a small field would have its border at a piece of the deep bed that reads the farthest:
choose.py NAME HOW_MANY. Of the squares of 0.4 mm of a large built bed (part3_wide) those that
need the most bed about them; for each the side on which that bed lies, found by widening the cut
on one side alone; and the centre of a field of 0.2 mm that has the piece 0.05 mm inside what it
saves, on that side."""
import json
import pickle
import sys

import fields_of as f
from part3 import factors, once

np = f.np
name, many = sys.argv[1], int(sys.argv[2])
rows = json.load(open(f"{f.HERE}/part3_wide_{name}_0.4.json"))["rows"]
done = pickle.load(open(f"{f.OUT}/{name}.pkl", "rb"))
bed, (_, at, side, _) = done["drains"], done["given"]
keep = once(bed)
a, b = bed["a"][keep], bed["b"][keep]
low = [np.minimum(bed[c][a], bed[c][b]) for c in ("x", "y")]
high = [np.maximum(bed[c][a], bed[c][b]) for c in ("x", "y")]
x, y = 0.5 * (low[0] + high[0]), 0.5 * (low[1] + high[1])
whole = factors(bed, keep)
last = {}
for r in rows:
    if r["others"]:
        last[r["x"], r["y"]] = (r["about"], r["by"], r["at"])
worst = sorted(last.items(), key=lambda kv: (-kv[1][0], -kv[1][1]))
room = side / 2 + 0.4 - 0.5 - 1.0
centres = []
for (x0, y0), (about, by, (px, py)) in worst:
    best = None
    for k, (dx, dy) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
        far = [about] * 4
        far[k] = about + 1.0
        cut = np.flatnonzero(
            (low[0] >= x0 - far[0]) & (high[0] <= x0 + 0.4 + far[1]) & (low[1] >= y0 - far[2]) & (high[1] <= y0 + 0.4 + far[3])
        )
        of_cut = np.full(len(keep), np.nan)
        of_cut[cut] = factors(bed, keep[cut])
        within = (x >= x0) & (x < x0 + 0.4) & (y >= y0) & (y < y0 + 0.4)
        left = int((np.abs(of_cut[within] / whole[within] - 1.0) > 1e-12).sum())
        if best is None or left < best[0]:
            best = (left, dx, dy)
    left, dx, dy = best
    # the piece lies 0.45 mm from the centre towards that side, and near the middle otherwise
    c = (round(px - 0.45 * dx, 3), round(py - 0.45 * dy, 3))
    if max(abs(c[0] - at[0]), abs(c[1] - at[1])) > room:
        continue
    if any(max(abs(c[0] - o[0]), abs(c[1] - o[1])) < 0.2 for o in centres):
        continue
    centres.append(c)
    print(f"square ({x0:.2f}, {y0:.2f}) needs more than {about} mm, by {100 * by:.2g} %, on the side ({dx}, {dy}); {left} pieces left; centre {c}", file=sys.stderr)
    if len(centres) >= many:
        break
print(" ".join(f"{u:g},{v:g}" for u, v in centres))
