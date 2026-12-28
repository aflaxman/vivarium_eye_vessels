"""make_table.py OUT.md : the table of the deep slab, docs/validation.md, 7.9, with the new column. The words and the printed columns are read from the document (read only), every other number from ../out/published_today.json, published_first_cuts.json and nine.json (all_rows.py).
How to run: /opt/vev/bin/python -B make_table.py ../table.md"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "..", "out"); DOC = "SCRATCH/wt/docs/validation.md"
T, F, N = (json.load(open(os.path.join(O, f + ".json"))) for f in ("published_today", "published_first_cuts", "nine"))
K = [("dark middle: width, mm", 2), ("height, mm", 2), ("ridges 80-0 um inside the rim, mm a mm2", 1), ("ridges 0-60 um outside", 1), ("ridges 150-300", 1), ("ridges 500-900", 1), ("brightness of ridges 0-60 um outside", 2), ("brightness 500-900", 2), None, None, None,
     ("turn over 60 um farther out, deg", 1), ("along the rim 500-900", 2), ("goes on for 200 um", 2), None, None, ("gathering points a mm2", 1), ("strongest place", 2), ("eighth place", 2), ("50-80", 2), ("80-120", 2), ("circle 50 um", 1), ("circle 110 um", 1), ("circle 200 um", 1), None, ("likeness to the upper one in the dark middle", 2), ("grains 80: length over width", 2), ("grains 80: per mm2", 0), None]
def r(x, d): return f"{x:.{d}f}".replace("-0.00", "0.00")
def ends(P, k, d): v = [p[k] for p in P.values()]; return r(min(v), d), r(max(v), d)
def off(e, printed, d): return [round((float(a) - float(b)) * 10 ** d) for a, b in zip(e, printed)]
def signed(o): return " and ".join(f"{v:+d}" if v else "0" for v in o)
lines = open(DOC, encoding="utf-8").read().split("\n"); i = next(j for j, l in enumerate(lines) if l.startswith("*The deep slab*, where a ridge")); i = next(j for j in range(i, len(lines)) if lines[j].startswith("|---")) + 1; rows = []
while lines[i].startswith("|"): rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
assert len(rows) == len(K) == 29, len(rows)
out = ["| | What is read | Published, four: printed | as I get it, files of today | as I get it, cuts of the first day | Simulated, nine: old column | **new: lowest to highest** | **new mean** | of the nine below / above the printed range | Definition reproduced (units off, low and high end) |", "|---|---|---|---|---|---|---|---|---|---|"]; facts = {}
for n, ((words, pub, old), k) in enumerate(zip(rows, K), 1):
    if k is None: out.append(f"| {n} | {words} | {pub} | - | - | {old} | not measured | - | - | **no** |"); continue
    key, d = k; p = pub.split(" to "); t, f = ends(T, key, d), ends(F, key, d); a, b = off(t, p, d), off(f, p, d); v = {e: float(r(q[key], d)) for e, q in N.items()}; low = [e for e in v if v[e] < float(p[0])]; high = [e for e in v if v[e] > float(p[1])]; m = sum(q[key] for q in N.values()) / len(N); w = max(map(abs, a)); u = max(map(abs, b))
    said = f"yes; today {signed(a)}, first day {signed(b)}" if w <= 2 else f"**with the cuts of the first day only**: {signed(b)}; today {signed(a)}"; assert w <= 2 or u <= 1, words
    e = ends(N, key, d); mean = r(m, d + 1); where = "" if float(p[0]) <= float(r(m, d)) <= float(p[1]) else " (outside)"
    out.append(f"| {n} | {words} | {pub} | {' to '.join(t)} | {' to '.join(f)} | {old} | **{' to '.join(e)}** | {mean}{where} | {len(low)} / {len(high)} | {said} |"); facts[n] = dict(words=words, low=low, high=high, mean=m, values={x: q[key] for x, q in N.items()})
mean = lambda P, k: sum(p[k] for p in P.values()) / len(P)
g = "grey under 0.3 mm"; circles = [f"circle {q} um" for q in (50, 80, 110, 150, 200)]; row = lambda P: ", ".join(r(mean(P, c), 1) for c in circles)
also = ["| Sentence | Published: printed | files of today | cuts of the first day | The nine: old | **new** | Definition reproduced |", "|---|---|---|---|---|---|---|",
    f"| ridges up to 80 um inside the rim, mean, mm per mm^2 | 1.1 | {r(mean(T, K[2][0]), 2)} | {r(mean(F, K[2][0]), 2)} | 0.7 | **{r(mean(N, K[2][0]), 2)}** | yes |",
    f"| turn over 60 um, mean, degrees | 12.7 | {r(mean(T, K[11][0]), 1)} | {r(mean(F, K[11][0]), 1)} | 14.1 | **{r(mean(N, K[11][0]), 1)}** | yes, one unit |",
    f"| grey of the tissue 0.15 mm and more from the rim under a Gaussian of 0.3 mm, spread over its mean | 0.045 to 0.106 | {' to '.join(ends(T, g, 3))} | {' to '.join(ends(F, g, 3))} | 0.032 to 0.042 | **{' to '.join(ends(N, g, 3))}**, mean {r(mean(N, g), 3)} | yes |",
    "| brighter ridges in pieces of more than 0.6 mm, mean | 0.48 | - | - | 0.56 | not measured | **no** (row 15) |",
    f"| lines across a circle of 0.05, 0.08, 0.11, 0.15, 0.2 mm, means (head of the crowns) | 3.6, 5.6, 8.0, 10.0, 11.2 | {row(T)} | {row(F)} | 4.1, 5.4, 7.5, 9.0, 11.2 | **{row(N)}** | yes, within two units |",
    "| share of the brightest tenth in five bands (deep_rim_wider) | 1.19, 1.20, 1.05, 0.85, 0.73 | - | - | 1.21, 1.16, 0.98, 0.90, 0.89 | not measured | **no** (rows 9 to 11) |",
    "| pieces of more than 0.6 mm (deep_sway_sd) | 0.45 to 0.49 | - | - | 0.50 to 0.58 | not measured | **no** (row 15) |"]
note = open(os.path.join(HERE, "table_notes.txt"), encoding="utf-8").read().split("@@@\n")
open(sys.argv[1], "w", encoding="utf-8").write(note[0] + "\n".join(out) + "\n\n" + note[1] + "\n".join(also) + "\n\n" + note[2])
print("wholly inside the printed range:", [n for n, f in facts.items() if not f["low"] and not f["high"]]); print("mean outside:", [n for n, k in enumerate(K, 1) if k and "(outside)" in out[n + 1]])
for n, f in facts.items(): print(n, f["words"][:60], "| below", " ".join(f"{e} ({f['values'][e]:.3f})" for e in f["low"]) or "-", "| above", " ".join(f"{e} ({f['values'][e]:.3f})" for e in f["high"]) or "-", "| mean", round(f["mean"], 4))
print("grey 0.3 mm:", sorted(round(q[g], 4) for q in N.values()), "mean", round(mean(N, g), 4)); print("circles, new:", [round(mean(N, c), 2) for c in circles], "inside the rim", round(mean(N, K[2][0]), 4), "turn", round(mean(N, K[11][0]), 3))
