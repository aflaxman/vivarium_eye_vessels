"""My counts of the six judging eyes of my sheets beside the colleague's numbers for the same eyes and variants
(build/results_judge.json), where both measure the same thing by their own code.

    python code/against_build.py     -> work/against_build.md
"""
import json

import numpy as np

from common import BUILD, JUDGING_SIX, ORDER, WORK

theirs = json.loads((BUILD / "results_judge.json").read_text())
PAIRS = [
    # (title, my key, their group, their key, absolute tolerance that I call "the same")
    ("nearest row of 40 um and more (mm)", "nearest_40", "tail", "nearest_ge40_mm", 0.005),
    ("nearest row of 60 um and more (mm)", "nearest_60", "tail", "nearest_ge60_mm", 0.005),
    ("widest row within 0.8 mm (um)", "widest_within_0.8", "tail", "widest_within_0.8_um", 0.05),
    ("thin rows at 0.8 to 1.5 mm: share within 30 degrees of the radius", "thin_radial_0.8_1.5", "thin_directions", "within_30_deg_of_the_radius_0.8_to_1.5", 0.02),
    ("thin rows at 0.8 to 1.5 mm: share more than 60 degrees off", "thin_round_0.8_1.5", "thin_directions", "more_than_60_deg_off_the_radius_0.8_to_1.5", 0.02),
    ("drawn length per area, 0.8 to 1.5 mm (mm/mm2)", "density_0.8_1.5", "density", "mm_per_mm2_0.8_to_1.5", 0.05),
    ("drawn length per area, 1.5 to 2 mm (mm/mm2)", "density_1.5_2.0", "density", "mm_per_mm2_1.5_to_2", 0.05),
    ("tissue farther than 150 um from a row, 0.8 to 1.5 mm (share)", "far_share_0.8_1.5", "density", "tissue_farther_than_150um_0.8_to_1.5", 0.004),
    ("tissue farther than 150 um from a row, 1.5 to 2 mm (share)", "far_share_1.5_2.0", "density", "tissue_farther_than_150um_1.5_to_2", 0.004),
    ("rows across the 1.2 mm circle", "across_1.2", "built_for", "rows_on_1.2", 0.5),
    ("of 15 um and more", "across_1.2_15", "built_for", "rows_on_1.2_ge15", 0.5),
    ("straight radial rows on the 1.2 mm circle (their definition) / spokes (mine)", "spokes_1.2", "built_for", "straight_radial_on_1.2", 0.5),
]
short = {"U": "U", "S": "S", "Bm": "B-", "B0": "B0", "Bs": "B*"}
lines = ["# My counts beside the colleague's, six judging eyes (2002, 2004, 2008, 2009, 2011, 104), five variants", "",
         "Thirty eye-variants per row. 'the same' is within the tolerance named; the definitions are each one's own.", "",
         "| quantity | cells within the tolerance | tolerance | largest difference (eye, variant: mine / theirs) | mean of mine: U / S / B- / B0 / B* | mean of theirs |", "|---|---|---|---|---|---|"]
for title, mine_key, group, their_key, tolerance in PAIRS:
    mine_vals, their_vals, worst = {n: [] for n in ORDER}, {n: [] for n in ORDER}, (0.0, "")
    same = total = 0
    for seed in JUDGING_SIX:
        mine = json.loads((WORK / "counts" / f"{seed}.json").read_text())
        for name in ORDER:
            m = mine[name][mine_key]
            t = theirs[str(seed)][name][group][their_key]
            if t is None or (isinstance(t, float) and np.isnan(t)):
                continue
            mine_vals[name].append(m)
            their_vals[name].append(t)
            total += 1
            same += int(abs(m - t) <= tolerance)
            if abs(m - t) > worst[0]:
                worst = (abs(m - t), f"{seed}, {short[name]}: {m:.3f} / {t:.3f}")
    lines.append(f"| {title} | {same} of {total} | {tolerance:g} | {worst[1] or 'none'} | " + " / ".join(f"{np.mean(mine_vals[n]):.3g}" for n in ORDER) + " | " + " / ".join(f"{np.mean(their_vals[n]):.3g}" for n in ORDER) + " |")
(WORK / "against_build.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
