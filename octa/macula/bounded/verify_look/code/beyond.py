"""How much of the node table changes beyond the reach of the stage, and tables for the fundus drawings.

    py.sh code/beyond.py      -> work/beyond.md, work/beyond.json

1. Node tables of my twelve eyes: the rows of tissue sites (site >= 0; one per site and type) of the unchanged
   table against the same site and type in the variant's, by the distance of the unchanged row from the
   fovea: rows that moved by more than 1 um and by more than 10 um, the largest move, rows whose lumen is off
   by more than 1 % and by more than 10 %, rows that only one of the two tables has.
2. The drawings (work/fundus.json): per ring, B* against U beside the same eye in another hand.
"""
import json

import numpy as np

from common import EYES, WORK, load_nodes

RINGS = (("within 1.5 mm", 0.0, 1.5), ("1.5 to 2.4 mm", 1.5, 2.4), ("2.4 to 4 mm", 2.4, 4.0), ("beyond 4 mm", 4.0, 1e9))
short = {"S": "S", "Bm": "B-", "B0": "B0", "Bs": "B*"}


def site_rows(nodes):
    sel = nodes["site"].to_numpy() >= 0
    key = nodes["vtype"].to_numpy()[sel].astype(np.int64) * 10_000_000 + nodes["site"].to_numpy()[sel]
    order = np.argsort(key)
    return key[order], nodes["x"].to_numpy()[sel][order], nodes["y"].to_numpy()[sel][order], nodes["radius"].to_numpy()[sel][order]


result: dict = {}
for seed in EYES:
    ku, xu, yu, ru = site_rows(load_nodes(seed, "U"))
    assert len(np.unique(ku)) == len(ku)
    result[seed] = {}
    for name in short:
        kv, xv, yv, rv = site_rows(load_nodes(seed, name))
        both, iu, iv = np.intersect1d(ku, kv, return_indices=True)
        dist = np.hypot(xu[iu], yu[iu])
        move = np.hypot(xv[iv] - xu[iu], yv[iv] - yu[iu]) * 1000.0
        with np.errstate(invalid="ignore", divide="ignore"):
            lumen = np.abs(rv[iv] / ru[iu] - 1.0)
        only_u = np.setdiff1d(np.arange(len(ku)), iu)
        only_v = np.setdiff1d(np.arange(len(kv)), iv)
        cell = {}
        for ring, lo, hi in RINGS:
            sel = (dist >= lo) & (dist < hi)
            du, dv = np.hypot(xu[only_u], yu[only_u]), np.hypot(xv[only_v], yv[only_v])
            cell[ring] = dict(rows=int(sel.sum()), moved_1um=int((move[sel] > 1).sum()), moved_10um=int((move[sel] > 10).sum()), largest_move_um=float(move[sel].max()) if sel.any() else 0.0,
                              lumen_1pct=int((lumen[sel] > 0.01).sum()), lumen_10pct=int((lumen[sel] > 0.10).sum()), same_to_the_bit=int(((move[sel] == 0) & (rv[iv][sel] == ru[iu][sel])).sum()),
                              only_unchanged=int(((du >= lo) & (du < hi)).sum()), only_variant=int(((dv >= lo) & (dv < hi)).sum()))
        cell["farthest_move_over_1um_mm"] = float(dist[move > 1].max()) if (move > 1).any() else 0.0
        cell["farthest_move_over_10um_mm"] = float(dist[move > 10].max()) if (move > 10).any() else 0.0
        cell["farthest_lumen_over_1pct_mm"] = float(dist[lumen > 0.01].max()) if (lumen > 0.01).any() else 0.0
        result[seed][name] = cell
lines = ["# Beyond the reach: the node tables of my twelve eyes, and the drawings", "", "## 1. Rows of tissue sites, variant against unchanged", ""]
for ring in ("2.4 to 4 mm", "beyond 4 mm"):
    lines += [f"**{ring}: rows that moved by more than 10 um / more than 1 um / rows whose lumen is off by more than 1 % (of the rows of that ring in both tables)**", "", "| eye | rows | " + " | ".join(short.values()) + " |", "|---|---|" + "---|" * len(short)]
    for seed in EYES:
        lines.append(f"| {seed} | {result[seed]['Bs'][ring]['rows']} | " + " | ".join(f"{result[seed][n][ring]['moved_10um']} / {result[seed][n][ring]['moved_1um']} / {result[seed][n][ring]['lumen_1pct']}" for n in short) + " |")
    lines.append("| **eyes with a row that moved by more than 10 um** | | " + " | ".join(f"{sum(result[s][n][ring]['moved_10um'] > 0 for s in EYES)} of 12" for n in short) + " |")
    lines.append("| **largest move (um), eye** | | " + " | ".join("{:.0f} ({})".format(*max((result[s][n][ring]['largest_move_um'], s) for s in EYES)) for n in short) + " |")
    lines.append("| **eyes with a lumen off by more than 10 %** | | " + " | ".join(f"{sum(result[s][n][ring]['lumen_10pct'] > 0 for s in EYES)} of 12" for n in short) + " |")
    lines.append("")
lines += ["**Farthest row (mm from the fovea) that moved by more than 10 um / by more than 1 um / whose lumen is off by more than 1 %**", "", "| eye | " + " | ".join(short.values()) + " |", "|---|" + "---|" * len(short)]
for seed in EYES:
    lines.append(f"| {seed} | " + " | ".join(f"{result[seed][n]['farthest_move_over_10um_mm']:.2f} / {result[seed][n]['farthest_move_over_1um_mm']:.2f} / {result[seed][n]['farthest_lumen_over_1pct_mm']:.2f}" for n in short) + " |")
lines.append("| **farthest of the 12** | " + " | ".join(f"{max(result[s][n]['farthest_move_over_10um_mm'] for s in EYES):.2f} / {max(result[s][n]['farthest_move_over_1um_mm'] for s in EYES):.2f} / {max(result[s][n]['farthest_lumen_over_1pct_mm'] for s in EYES):.2f}" for n in short) + " |")
lines.append("")

# 2. the drawings
fundus = json.loads((WORK / "fundus.json").read_text())
seeds = list(fundus["eyes"])
lines += ["## 2. The drawings of the seeds 101 to 108 (vnv.observation.render, the report's frame and hand): B* against U, and U against U by another hand", "",
          "study = (vessel pixels of U with none of the other within 2 px + the reverse) / vessel pixels of U; exact = pixels that differ / pixels of either.", "",
          "| ring | study: B* against U | study: another hand | eyes in which B* is above the other hand of the same eye | exact: B* against U | exact: another hand | vessel pixels of U without one of B* within 2 px | the reverse | vessel pixels, B* over U (eyes with more / fewer) |", "|---|---|---|---|---|---|---|---|---|"]
for ring in ("within 1.5 mm", "1.5 to 2.4 mm", "2.4 to 4 mm", "beyond 4 mm", "beyond 2.4 mm"):
    b, h = fundus["pooled"]["bounded_against_unchanged"][ring], fundus["pooled"]["another_hand_against_unchanged"][ring]
    above = sum(x > y for x, y in zip(b["study_per_eye"], h["study_per_eye"]))
    more = sum(v > 1 for v in b["pixels_b_over_a_per_eye"])
    lines.append(f"| {ring} | {b['study']:.3f} | {h['study']:.3f} | {above} of 8 | {b['exact']:.3f} | {h['exact']:.3f} | {100 * b['lost']:.1f} % | {100 * b['new']:.1f} % | {b['pixels_b_over_a']:.3f} ({more} / {8 - more}) |")
lines += ["", "**The study's measure per eye, B* against U (the same eye by another hand)**", "", "| ring | " + " | ".join(seeds) + " | greatest |", "|---|" + "---|" * (len(seeds) + 1)]
for ring in ("within 1.5 mm", "1.5 to 2.4 mm", "2.4 to 4 mm", "beyond 4 mm"):
    b, h = fundus["pooled"]["bounded_against_unchanged"][ring]["study_per_eye"], fundus["pooled"]["another_hand_against_unchanged"][ring]["study_per_eye"]
    lines.append(f"| {ring} | " + " | ".join(f"{x:.3f} ({y:.3f})" for x, y in zip(b, h)) + f" | {max(b):.3f} ({max(h):.3f}) |")
lines.append("")
(WORK / "beyond.md").write_text("\n".join(lines) + "\n")
(WORK / "beyond.json").write_text(json.dumps(result, indent=1))
print("\n".join(lines))
