"""(second agent) The holes of every measured 6 mm field, one row per eye and state, from rec/holes/e*.json (jb_holes.py): each number by itself.
    python jc_holes_eye.py"""
import glob, json
from collections import Counter
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
recs = {json.load(open(p))["eye"]: json.load(open(p)) for p in sorted(glob.glob(str(J / "rec" / "holes" / "e*.json")))}
ST = ("D", "A", "F")
print("| eye | state | superficial bed alone: largest circle, um (where) | slab to the IPL/INL boundary: largest circle, um (where) | slab, share beyond 30 um, whole field % | slab, deficits above 28,000 um2 outside the centre | slab, drawn mask: spaces above 0.03 mm2 in the field (within 1 mm of the fovea) | superficial bed alone, drawn mask: the same |")
print("|---|---|---|---|---|---|---|---|")
agg = {s: Counter() for s in ST}
num = {s: {k: [] for k in ("c1", "cs", "d30", "d28", "sp", "sp1", "b1", "b11")} for s in ST}
for eye, r in recs.items():
    for s in ST:
        b1, sl = r["views"]["bed1"][s], r["views"]["slab"][s]
        c1, cs = b1["three_largest_circles (um across, x, y, where)"][0], sl["three_largest_circles (um across, x, y, where)"][0]
        big = sl["deficits_above_28000um2_outside_the_centre (um2, x, y, where)"]
        sp = sl["picture"]["in_the_6mm_field"]; sp1 = sl["picture"]["within_1mm_of_the_fovea"]
        bp = b1["picture"]["in_the_6mm_field"]; bp1 = b1["picture"]["within_1mm_of_the_fovea"]
        for row in sp["above_0.03mm2 (mm2, x, y, where, minor axis um)"]:
            agg[s][row[3]] += 1
        for k, v in (("c1", c1[0]), ("cs", cs[0]), ("d30", sl["deficits"]["whole image (6 x 6 mm)"]["share_beyond_30um_%"]), ("d28", len(big)), ("sp", sp["above_0.03mm2"]), ("sp1", sp1["above_0.03mm2"]), ("b1", bp["above_0.03mm2"]), ("b11", bp1["above_0.03mm2"])):
            num[s][k].append(v)
        print(f"| {eye} | {s} | {c1[0]} ({c1[3]}) | {cs[0]} ({cs[3]}) | {sl['deficits']['whole image (6 x 6 mm)']['share_beyond_30um_%']} | {len(big)}" + (f" ({', '.join(str(b[0]) + ' ' + b[3] for b in big)})" if big else "") + f" | {sp['above_0.03mm2']} ({sp1['above_0.03mm2']}) | {bp['above_0.03mm2']} ({bp1['above_0.03mm2']}) |")
def mm(v, d=1):
    v = np.asarray(v, float)
    return f"{v.mean():.{d}f} ({v.min():.{d}f} to {v.max():.{d}f})"
print()
print(f"| mean (least to most), {len(recs)} eyes | state | superficial alone: largest circle | slab: largest circle | slab: beyond 30 um % | slab: deficits above 28,000 um2 | slab mask: spaces above 0.03 mm2 in the field | within 1 mm | superficial alone mask: in the field | within 1 mm |")
print("|---|---|---|---|---|---|---|---|---|---|")
for s in ST:
    n = num[s]
    print(f"| | {s} | {mm(n['c1'])} | {mm(n['cs'])} | {mm(n['d30'], 2)} | {mm(n['d28'], 2)} | {mm(n['sp'])} | {mm(n['sp1'], 2)} | {mm(n['b1'])} | {mm(n['b11'], 2)} |")
print()
for s in ST:
    quad = Counter(); ring = Counter()
    for k, v in agg[s].items():
        rg, q = k.rsplit(" ", 1)
        quad[q] += v; ring[rg] += v
    print(f"where the spaces above 0.03 mm2 of the slab mask lie, {s}, all eyes together: by ring {dict(ring)}; by side {dict(quad)}")
