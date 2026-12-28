"""Where a field saves other lumens with a halo of 1.5 than of 2.0 mm: the pieces of its deep bed,
as the drains module got it, that lie in what is saved and whose factor differs; what drains
through the worst of them in either build; and where the nearest line lies that only one has.

why.py NAME (a field of out/ without its halo)"""
import pickle
import sys

import fields_of as f
from part3 import once
from part4 import inside, lined, table

np = f.np
name = sys.argv[1]
done = [pickle.load(open(f"{f.OUT}/{name}_h{h}.pkl", "rb")) for h in ("1.5", "2")]
box, saved = done[0]["laid_in"], done[0]["saved"]
RULE = (0.1, 0.18, 0.55, 1.9)  # unit, power and the bounds of drains.Rule
of = []
for d in done:
    bed = d["drains"]
    keep = once(bed)
    a, b = bed["a"][keep], bed["b"][keep]
    key = lined(table(bed["x"], bed["y"], a, b, []))
    factor = (bed["after"] / bed["before"])[keep]
    of.append(dict(
        key=key, factor=factor, x=0.5 * (bed["x"][a] + bed["x"][b]), y=0.5 * (bed["y"][a] + bed["y"][b]),
        share=RULE[0] * factor ** (1 / RULE[1]), held=(factor >= RULE[3] - 1e-9) | (factor <= RULE[2] + 1e-9),
    ))
p, q = of
order = np.argsort(q["key"], kind="stable")
at = np.minimum(np.searchsorted(q["key"][order], p["key"]), len(order) - 1)
same = q["key"][order][at] == p["key"]
i, j = np.flatnonzero(same), order[at[same]]
by = np.abs(p["factor"][i] - q["factor"][j]) / np.minimum(p["factor"][i], q["factor"][j])
off = inside(p["x"][i], p["y"][i], saved)
some = np.flatnonzero((by > 1e-9) & (off > 0))
print(f"{name}: {len(some)} pieces of the deep bed in what is saved with another factor")
alone = [~np.isin(p["key"], q["key"]), ~np.isin(q["key"], p["key"])]
ax = np.r_[p["x"][alone[0]], q["x"][alone[1]]]
ay = np.r_[p["y"][alone[0]], q["y"][alone[1]]]
for k in some[np.argsort(-by[some])][:4]:
    x, y = p["x"][i[k]], p["y"][i[k]]
    away = np.maximum(np.abs(ax - x), np.abs(ay - y))
    m = int(np.argmin(away))
    print(f"   ({x:.3f}, {y:.3f}), {off[k]:.3f} mm inside: factor {p['factor'][i[k]]:.3f} and {q['factor'][j[k]]:.3f}, so {p['share'][i[k]]:.3f} and {q['share'][j[k]]:.3f} mm drain through it{' (held)' if p['held'][i[k]] or q['held'][j[k]] else ''}; the nearest line that only one has lies {away[m]:.3f} mm away, {inside(ax[m], ay[m], box):.3f} mm inside the box of the lines, at ({ax[m]:.3f}, {ay[m]:.3f})")
