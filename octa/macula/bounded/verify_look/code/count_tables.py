"""Tables of work/counts/SEED.json: per eye, then the mean, the worst eye and the eyes beyond a stated limit.

    python code/count_tables.py     -> work/counts_tables.md, work/counts_summary.json
"""
import json

import numpy as np

from common import FRESH_SIX, JUDGING_SIX, ORDER, WORK

EYES = JUDGING_SIX + FRESH_SIX
data = {seed: json.loads((WORK / "counts" / f"{seed}.json").read_text()) for seed in EYES}
short = {"U": "U", "S": "S", "Bm": "B-", "B0": "B0", "Bs": "B*"}
# (key, title, decimals, which end is the worst, [(text of a limit, test)], relative to U as well)
TABLES = [
    ("nearest_40", "a. Nearest row of 40 um and more (mm from the fovea)", 2, "least", [("within 0.6 mm", lambda v, u: v < 0.6), ("within 0.85 mm", lambda v, u: v < 0.85), ("more than 0.05 mm nearer than in U", lambda v, u: v < u - 0.05)]),
    ("widest_within_0.8", "a. Widest row within 0.8 mm of the fovea (um)", 1, "greatest", [("40 um and more", lambda v, u: v >= 40), ("more than a tenth wider than in U", lambda v, u: v > 1.1 * u)]),
    ("widest_at_rim", "a. Widest row at the rim (its middle less than 0.15 mm outside the planned outline; um)", 1, "greatest", [("30 um and more", lambda v, u: v >= 30), ("40 um and more", lambda v, u: v >= 40), ("more than a tenth wider than in U", lambda v, u: v > 1.1 * u)]),
    ("along_rim_mm_25", "b. Rows of 25 um and more along the rim (within 0.3 mm outside the outline, more than 60 degrees off the radius; mm)", 2, "greatest", [("0.5 mm and more", lambda v, u: v >= 0.5), ("more than 0.2 mm more than in U", lambda v, u: v > u + 0.2)]),
    ("along_rim_mm_20", "b. The same for rows of 20 um and more (mm)", 2, "greatest", [("0.5 mm and more", lambda v, u: v >= 0.5), ("more than 0.2 mm more than in U", lambda v, u: v > u + 0.2)]),
    ("thin_round_0.8_1.5", "c. Rows under 15 um at 0.8 to 1.5 mm: share of their length more than 60 degrees off the radius (no direction: 0.33)", 2, "greatest", [("above 0.5", lambda v, u: v > 0.5), ("above 0.4", lambda v, u: v > 0.4)]),
    ("thin_radial_0.8_1.5", "c. The same rows: share within 30 degrees of the radius (no direction: 0.33)", 2, "greatest", [("above 0.4", lambda v, u: v > 0.4)]),
    ("thin_mm_0.8_1.5", "c. Length of rows under 15 um at 0.8 to 1.5 mm (mm)", 1, "least", [("more than a fifth less than in U", lambda v, u: v < 0.8 * u)]),
    ("twigs_right_share_2.4", "d. Side branches within 2.4 mm that leave at 70 to 110 degrees (share)", 2, "greatest", [("above 0.5", lambda v, u: v > 0.5)]),
    ("twig_angle_median_2.4", "d. Median angle at which a side branch leaves its trunk, within 2.4 mm (degrees)", 0, "greatest", [("above 70", lambda v, u: v > 70)]),
    ("combs", "d. Combs (four or more twigs at right angles on 0.5 mm of one trunk), within 2.4 mm", 0, "greatest", [("more than in U", lambda v, u: v > u), ("three or more than in U", lambda v, u: v >= u + 3)]),
    ("artery_beside_vein_mm", "e. Arterial rows of 20 um and more within 2 mm that run beside a venous row of 20 um and more (within 0.1 mm and 30 degrees; mm)", 2, "greatest", [("more than 0.3 mm more than in U", lambda v, u: v > u + 0.3)]),
    ("av_crossings_1.8", "e. Crossings of an arterial with a venous row of 12 um and more within 1.8 mm", 0, "greatest", [("more than a fifth more than in U", lambda v, u: v > 1.2 * u), ("more than a fifth fewer than in U", lambda v, u: v < 0.8 * u)]),
    ("braids", "e. Braids (two such crossings of one arterial with one venous course less than 0.4 mm apart)", 0, "greatest", [("more than in U", lambda v, u: v > u), ("one or more", lambda v, u: v >= 1)]),
    ("far_share_0.8_1.5", "f. Tissue farther than 0.15 mm from every row, 0.8 to 1.5 mm (share)", 3, "greatest", [("above 0.03", lambda v, u: v > 0.03)]),
    ("far_share_1.5_2.0", "f. Tissue farther than 0.15 mm from every row, 1.5 to 2 mm (share)", 3, "greatest", [("above 0.03", lambda v, u: v > 0.03)]),
    ("largest_patch_mm2", "f. Largest patch of tissue farther than 0.15 mm from every row, between 0.8 and 2.4 mm (mm2)", 3, "greatest", [("0.05 mm2 and more", lambda v, u: v >= 0.05), ("more than twice that of U", lambda v, u: v > 2 * u)]),
    ("greatest_distance_0.8_2.4", "f. Greatest distance of tissue from every row, between 0.8 and 2.4 mm (mm)", 3, "greatest", [("0.25 mm and more", lambda v, u: v >= 0.25), ("more than 0.05 mm more than in U", lambda v, u: v > u + 0.05)]),
    ("density_0.8_1.5", "g. Drawn length per area, 0.8 to 1.5 mm (mm/mm2)", 2, "least", [("more than a tenth below U", lambda v, u: v < 0.9 * u)]),
    ("density_1.5_2.0", "g. Drawn length per area, 1.5 to 2 mm (mm/mm2)", 2, "least", [("more than a tenth below U", lambda v, u: v < 0.9 * u)]),
    ("density_macula_over_surround", "g. Drawn length per area at 0.8 to 2 mm over that at 2.4 to 4 mm", 2, "least", [("below 1", lambda v, u: v < 1.0)]),
    ("across_1.2", "h. Rows across the 1.2 mm circle", 0, "greatest", [("more than a fifth fewer than in U", lambda v, u: v < 0.8 * u)]),
    ("across_1.2_15", "h. Rows of 15 um and more across the 1.2 mm circle", 0, "greatest", [("more than a fifth fewer than in U", lambda v, u: v < 0.8 * u)]),
    ("spokes_1.2", "h. Spokes on the 1.2 mm circle (a course of 200 um that is straight and within 20 degrees of the radius)", 0, "greatest", [("fewer than in U", lambda v, u: v < u), ("three or more fewer than in U", lambda v, u: v <= u - 3)]),
    ("spokes_1.0", "h. Spokes on the 1.0 mm circle", 0, "greatest", [("fewer than in U", lambda v, u: v < u)]),
]
lines = ["# What I saw, counted: twelve eyes (six judging: 2002, 2004, 2008, 2009, 2011, 104; six fresh: 3001 to 3006)", ""]
summary: dict = {}
for key, title, decimals, worst, limits in TABLES:
    lines += [f"**{title}**", "", "| eye | " + " | ".join(short[n] for n in ORDER) + " |", "|---|" + "---|" * len(ORDER)]
    values = {n: np.array([data[s][n][key] for s in EYES], float) for n in ORDER}
    for i, seed in enumerate(EYES):
        lines.append(f"| {seed}{' (fresh)' if seed in FRESH_SIX else ''} | " + " | ".join(f"{values[n][i]:.{decimals}f}" for n in ORDER) + " |")
    lines.append("| **mean of the 12** | " + " | ".join(f"{np.nanmean(values[n]):.{max(decimals, 1)}f}" for n in ORDER) + " |")
    lines.append("| mean of the six judging / the six fresh | " + " | ".join(f"{np.nanmean(values[n][:6]):.{max(decimals, 1)}f} / {np.nanmean(values[n][6:]):.{max(decimals, 1)}f}" for n in ORDER) + " |")
    pick = np.nanargmin if worst == "least" else np.nanargmax
    lines.append(f"| **worst eye** ({worst}) | " + " | ".join(f"{values[n][pick(values[n])]:.{decimals}f} (eye {EYES[int(pick(values[n]))]})" for n in ORDER) + " |")
    summary[key] = {"mean": {n: float(np.nanmean(values[n])) for n in ORDER}, "worst": {n: [float(values[n][pick(values[n])]), EYES[int(pick(values[n]))]] for n in ORDER}, "limits": {}, "per_eye": {n: values[n].tolist() for n in ORDER}}
    for text, test in limits:
        counts = {n: int(sum(bool(test(v, u)) for v, u in zip(values[n], values["U"]))) for n in ORDER}
        which = {n: [EYES[i] for i, (v, u) in enumerate(zip(values[n], values["U"])) if test(v, u)] for n in ORDER}
        lines.append(f"| **eyes: {text}** | " + " | ".join(f"{counts[n]} of 12" for n in ORDER) + " |")
        summary[key]["limits"][text] = {"count": counts, "eyes": which}
    lines.append("")
(WORK / "counts_tables.md").write_text("\n".join(lines) + "\n")
(WORK / "counts_summary.json").write_text(json.dumps(summary, indent=1))
# a short view for the terminal: means and limit counts only
for key, title, decimals, worst, limits in TABLES:
    s = summary[key]
    print(f"{key:28s} mean " + " ".join(f"{short[n]} {s['mean'][n]:.{max(decimals, 1)}f}" for n in ORDER) + " | worst " + " ".join(f"{short[n]} {s['worst'][n][0]:.{decimals}f}({s['worst'][n][1]})" for n in ORDER))
    for text in s["limits"]:
        print(f"    {text}: " + " ".join(f"{short[n]} {s['limits'][text]['count'][n]}" for n in ORDER))
