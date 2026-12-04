"""Tables from verify/work/tree_count.json (my count on the node tables) beside the colleague's
(work/tree_counts_6001_6008.json), and what the trees say about the branching of an arteriole that
runs towards the fovea (Yu 2010: about 10 generations and 3.5 orders within 1.2 mm of length).

    run.sh verify/code/tree_tables.py
"""
from __future__ import annotations

import json
import pickle
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
mine = json.loads((HERE / "work" / "tree_count.json").read_text())
theirs = json.loads((HERE.parent / "work" / "tree_counts_6001_6008.json").read_text())
for _s in theirs:  # a circle that no row crosses has no entry in the colleague's file
    for _r in ("0.30", "0.45", "0.60", "0.80", "1.00", "1.20"):
        theirs[_s]["circles"].setdefault(_r, {"all": 0, "kept at 15": 0, "kept at 20": 0})
seeds = sorted(mine)
RADII = (0.45, 0.60, 0.80, 1.00, 1.20)
CLASSES = ((0, 12), (12, 15), (15, 18), (18, 20), (20, 25), (25, 30), (30, 40), (40, 1e9))
NAMES = ("<12", "12-15", "15-18", "18-20", "20-25", "25-30", "30-40", ">=40")


def per_eye(radius, pick):
    return np.array([sum(1 for c in mine[s]["crossings"] if c["radius_mm"] == radius and pick(c)) for s in seeds], float)


def fmt(v):
    return f"{v.mean():5.1f} +- {v.std(ddof=1):3.1f} ({v.min():.0f}-{v.max():.0f})"


out = {}
print("traits: calibre", [round(mine[s]["traits"]["caliber"], 3) for s in seeds], "mean %.3f" % np.mean([mine[s]["traits"]["caliber"] for s in seeds]))
print("        vein/artery", [round(mine[s]["traits"]["vein_to_artery"], 3) for s in seeds])
print("        engine zone radius", [round(mine[s]["traits"]["faz_radius"], 3) for s in seeds], "| nearest node to the fovea", [round(mine[s]["nearest_node_to_fovea_mm"], 3) for s in seeds])
print("rows crossing 0.30 mm:", per_eye(0.30, lambda c: True))

print("\n== A. All crossings; by lumen class of an eye of average calibre (the colleague's classes); mean +- SD (range) of 8 eyes")
print("circle | all | " + " | ".join(NAMES) + " | >=15 | >=18 | >=20 | >=25 | colleague: all, >=15, >=20")
for r in RADII:
    cells = [fmt(per_eye(r, lambda c: True))]
    cells += [f"{per_eye(r, lambda c, lo=lo, hi=hi: lo <= c['average_um'] < hi).mean():.1f}" for lo, hi in CLASSES]
    cells += [fmt(per_eye(r, lambda c, cut=cut: c["average_um"] >= cut)) for cut in (15, 18, 20, 25)]
    t = [theirs[s]["circles"][f"{r:.2f}"] for s in seeds]
    cells.append(f"{np.mean([e['all'] for e in t]):.1f}, {np.mean([e['kept at 15'] for e in t]):.1f}, {np.mean([e['kept at 20'] for e in t]):.1f}")
    out[f"A|{r}"] = cells
    print(f"{r:.2f} | " + " | ".join(cells))
agree = all(int(per_eye(r, lambda c: True)[i]) == theirs[s]["circles"][f"{r:.2f}"]["all"] for r in RADII for i, s in enumerate(seeds))
agree15 = all(int(per_eye(r, lambda c: c["average_um"] >= 15)[i]) == theirs[s]["circles"][f"{r:.2f}"]["kept at 15"] for r in RADII for i, s in enumerate(seeds))
print("every count of all rows equal to the colleague's, eye by eye:", agree, "| of rows of 15 um and more:", agree15)
for r in RADII:
    d = [(s, int(per_eye(r, lambda c: True)[i]), theirs[s]["circles"][f"{r:.2f}"]["all"]) for i, s in enumerate(seeds) if int(per_eye(r, lambda c: True)[i]) != theirs[s]["circles"][f"{r:.2f}"]["all"]]
    if d:
        print("   differences on", r, d)

print("\n== B. The same by the lumen the row has in ITS eye (what a picture shows), not in an eye of average calibre")
print("circle | " + " | ".join(NAMES) + " | >=15 | >=18 | >=20 | >=25 | >=30")
for r in RADII:
    cells = [f"{per_eye(r, lambda c, lo=lo, hi=hi: lo <= c['lumen_um'] < hi).mean():.1f}" for lo, hi in CLASSES]
    cells += [fmt(per_eye(r, lambda c, cut=cut: c["lumen_um"] >= cut)) for cut in (15, 18, 20, 25, 30)]
    out[f"B|{r}"] = cells
    print(f"{r:.2f} | " + " | ".join(cells))

print("\n== C. Arteries / veins, and which way the vessel runs at the crossing (in = the root side lies outside the circle)")
print("circle | arteries all, >=15, >=20, >=25 | veins all, >=15, >=20, >=25 | share running in: all, >=15, >=20 | flow carried in by arteries (mm2 of tissue) against the tissue inside the circle less the zone")
for r in RADII:
    a = [per_eye(r, lambda c, cut=cut: c["vtype"] == 1 and c["average_um"] >= cut).mean() for cut in (0, 15, 20, 25)]
    v = [per_eye(r, lambda c, cut=cut: c["vtype"] == 2 and c["average_um"] >= cut).mean() for cut in (0, 15, 20, 25)]
    inn = [per_eye(r, lambda c, cut=cut: c["enters"] and c["average_um"] >= cut).sum() / max(per_eye(r, lambda c, cut=cut: c["average_um"] >= cut).sum(), 1) for cut in (0, 15, 20)]
    net = np.array([sum((1 if c["enters"] else -1) * c["flow_mm2"] for c in mine[s]["crossings"] if c["radius_mm"] == r and c["vtype"] == 1) for s in seeds])
    area = np.array([np.pi * (r * r - min(mine[s]["traits"]["faz_radius"], r) ** 2) for s in seeds])
    print(f"{r:.2f} | " + ", ".join(f"{x:.1f}" for x in a) + " | " + ", ".join(f"{x:.1f}" for x in v) + " | " + ", ".join(f"{x:.2f}" for x in inn) + f" | {net.mean():.2f} against {area.mean():.2f}")

print("\n== D. Course of the rows at the crossing: share within 20 degrees of the radius; share straight over 200 um (length over chord <= 1.03); median rms from a line (um)")
print("circle | <15 | 15-20 | 20-25 | >=25")
for r in RADII:
    cells = []
    for lo, hi in ((0, 15), (15, 20), (20, 25), (25, 1e9)):
        cs = [c for s in seeds for c in mine[s]["crossings"] if c["radius_mm"] == r and lo <= c["average_um"] < hi]
        loc = np.array([c["length_over_chord"] for c in cs], float)
        rms = np.array([c["rms_um"] for c in cs], float)
        ang = np.array([c["angle_deg"] for c in cs], float)
        ok = np.isfinite(loc)
        cells.append(f"{np.mean(ang <= 20):.2f}; {np.mean(loc[ok] <= 1.03) if ok.any() else float('nan'):.2f}; {np.median(rms[ok]) if ok.any() else float('nan'):.1f} (n {len(cs)}, followed {ok.mean() if len(cs) else 0:.2f})")
    print(f"{r:.2f} | " + " | ".join(cells))

# ---- Yu 2010: an arteriole that supplies the parafovea has about 10 generations and 3.5 orders within 1.2 mm
print("\n== E. The arterioles and venules that run into the 3 mm field (cross the circle of 1.5 mm inwards with 20 um or more):")
print("     along 1.2 mm of the main course (the child of the larger flow): side branches, and the lumen at the start and the end")
rows_out = []
for s in seeds:
    nodes = pickle.loads((HERE / "work" / "eyes" / f"eye{s}.pkl").read_bytes())
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    par = nodes["parent"].to_numpy().astype(int)
    vt = nodes["vtype"].to_numpy().astype(int)
    lum = 2000.0 * nodes["radius"].to_numpy(float)
    flow = nodes["flow"].to_numpy(float)
    n = len(nodes)
    kids = [[] for _ in range(n)]
    for i in np.nonzero(par >= 0)[0]:
        kids[par[i]].append(i)
    rr = np.hypot(x, y)
    start = [i for i in np.nonzero(par >= 0)[0] if rr[par[i]] > 1.5 >= rr[i] and lum[i] >= 20.0]
    # Strahler order of every row, from the tips (a tip is order 1)
    order = np.ones(n, int)
    depth_first = np.argsort(-np.array([0] * n))  # placeholder, replaced below by a proper post-order
    stack, post = [i for i in range(n) if par[i] < 0], []
    while stack:
        i = stack.pop()
        post.append(i)
        stack.extend(kids[i])
    for i in post[::-1]:
        if kids[i]:
            o = sorted((order[k] for k in kids[i]), reverse=True)
            order[i] = o[0] + 1 if len(o) > 1 and o[0] == o[1] else o[0]
    for i in start:
        here, done, branches, side_lumens = i, 0.0, 0, []
        while done < 1.2 and kids[here]:
            ks = sorted(kids[here], key=lambda k: -flow[k])
            if len(ks) > 1:
                branches += len(ks) - 1
                side_lumens += [lum[k] for k in ks[1:]]
            nxt = ks[0]
            done += float(np.hypot(x[nxt] - x[here], y[nxt] - y[here]))
            here = nxt
        rows_out.append({"seed": s, "vtype": int(vt[i]), "lumen_start": float(lum[i]), "lumen_end": float(lum[here]), "length_followed": done, "side_branches": branches, "side_lumen_median": float(np.median(side_lumens)) if side_lumens else float("nan"), "orders_dropped": int(order[i] - order[here]), "order_start": int(order[i]), "ended_before_1.2mm": bool(done < 1.2)})
per_eye_n = [sum(1 for r in rows_out if r["seed"] == s) for s in seeds]
per_eye_a = [sum(1 for r in rows_out if r["seed"] == s and r["vtype"] == 1) for s in seeds]
print(f"  such vessels per eye: {np.mean(per_eye_n):.1f} +- {np.std(per_eye_n, ddof=1):.1f} ({min(per_eye_n)} to {max(per_eye_n)}), of them arterial {np.mean(per_eye_a):.1f}   [Yu 2010: about nine pairs supply the parafovea; Bonnin 2015: 7 pairs obvious on a 3 mm scan]")
for name, vtype in (("arterial", 1), ("venous", 2)):
    g = [r for r in rows_out if r["vtype"] == vtype]
    full = [r for r in g if not r["ended_before_1.2mm"]]
    print(f"  {name}: n {len(g)}, followed the whole 1.2 mm {len(full)}; lumen at the start {np.median([r['lumen_start'] for r in g]):.1f} um (quartiles {np.percentile([r['lumen_start'] for r in g], 25):.1f} to {np.percentile([r['lumen_start'] for r in g], 75):.1f}); after 1.2 mm {np.median([r['lumen_end'] for r in full]) if full else float('nan'):.1f} um;"
          f" side branches along the way {np.mean([r['side_branches'] for r in g]):.1f} (per mm {np.sum([r['side_branches'] for r in g]) / np.sum([r['length_followed'] for r in g]):.1f}); their lumen, median {np.nanmedian([r['side_lumen_median'] for r in g]):.1f} um; Strahler orders dropped {np.mean([r['orders_dropped'] for r in g]):.1f}")
out["E"] = rows_out
(HERE / "work" / "tree_tables.json").write_text(json.dumps(out) + "\n")
