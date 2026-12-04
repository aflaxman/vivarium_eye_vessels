"""ftab.py TAG [TAG ...] [--json OUT]: the flow rows of the bed from judge B's solve with the specification's boundary conditions
(jcode/flow_solve.py, unchanged; case A; the ring 0.5 to 1.4 mm), per eye and the mean: the share of the bed's length below a
tenth of its mean speed (the "still tenth"; F5 asks at most 0.06 of the other beds), below 0.1 mm/s, the mean speed by length, and
the same share for the superficial bed and for all capillaries. The tag ``first`` reads the second judge's files of the first
rebuild (octa/round3/nfl/judge/work/flow)."""
import glob
import json
import os
import sys

import numpy as np

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JUDGE = os.path.join(os.path.dirname(os.path.dirname(B)), "nfl", "judge", "work", "flow")
tags = [a for a in sys.argv[1:] if not a.startswith("--") and not a.endswith(".json")]
out = {}
for tag in tags:
    paths = sorted(glob.glob(f"{JUDGE}/nfl_*_fovea3.json")) if tag == "first" else sorted(glob.glob(f"{B}/work/m/{tag}/flow_*.json"))
    rows = {}
    for path in paths:
        name = os.path.basename(path)
        eye = int(name.split("_")[1]) if tag == "first" else int(name.split("eye")[1][:4])
        d = json.load(open(path))
        case = [v for k, v in d["cases"].items() if k.startswith("A:")][0]
        ring = case["capillaries"]["ring 0.5 to 1.4 mm"]
        bed = ring.get("nerve fibre layer")
        if not bed:
            continue
        rows[eye] = dict(still=bed["share_of_length_below_a_tenth_of_the_mean_speed"], below_01=bed["share_of_length_with_red_cells_below_0.1_mm_s"],
                         speed=bed["red_cell_speed_mm_s (by length)"]["mean"], vessels=bed["vessels"],
                         svp_still=ring["superficial"]["share_of_length_below_a_tenth_of_the_mean_speed"], svp_speed=ring["superficial"]["red_cell_speed_mm_s (by length)"]["mean"],
                         all_still=ring["all capillaries"]["share_of_length_below_a_tenth_of_the_mean_speed"], not_solved=json.dumps(case["not_solved"])[:60])
    out[tag] = rows
    print(f"== {tag}")
    for eye, r in rows.items():
        print(f"  eye {eye}: bed below a tenth of its mean speed {r['still']:.3f} | below 0.1 mm/s {r['below_01']:.3f} | mean speed {r['speed']:.2f} mm/s ({r['vessels']} vessels) | superficial {r['svp_still']:.3f}, {r['svp_speed']:.2f} mm/s | all {r['all_still']:.3f}")
    if rows:
        for key in ("still", "below_01", "speed", "svp_still", "all_still"):
            v = [r[key] for r in rows.values()]
            print(f"  mean {key}: {np.mean(v):.3f} +- {np.std(v, ddof=1) if len(v) > 1 else 0:.3f} (n {len(v)})")
if "--json" in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
