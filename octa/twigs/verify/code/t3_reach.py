"""How near is T3 to judging a twig differently in two fields? For every twig below 20 um with a row in the
3 mm field proper: how far outside the field proper does its farthest tip lie, and does the description of the
3 mm network list a unit at every tip of the twig (T3 reads the pattern of a twig from the units listed in the
description of the field)? Eyes 6001 to 6008, three designs. Uses the colleague's tree_of for the twigs."""
import json, pickle, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "code"))
import twigs as T
PREFIX = {"lobules": str(OCTA / "round2/lobules/networks/{eye}_fovea3mm"), "fitted": str(OCTA / "round2/fitted/networks/{eye}_fovea3mm"), "sprouts": str(OCTA / "round2/sprouts/networks/eye{eye}_3mm_fovea")}
out = {}
for design in PREFIX:
    tot = {"twigs": 0, "tips": 0, "tips_without_listed_unit": 0, "twigs_with_a_tip_without_unit": 0, "twigs_with_a_tip_outside_field_and_margin": 0, "farthest_tip_mm": 0.0, "units_reach_mm": []}
    for eye_id in range(6001, 6009):
        meta = json.loads(Path(PREFIX[design].format(eye=eye_id) + ".json").read_text())
        eye = pickle.loads((HERE / "work" / "eyes" / f"eye{eye_id}.pkl").read_bytes())
        tree = T.tree_of(eye, 20.0)
        units = np.array([[u["x"], u["y"]] for u in meta["units"]])
        tot["units_reach_mm"].append(float(np.abs(units).max()))
        finder = cKDTree(units)
        half = 1.5
        margin = half + float(meta["field"].get("margin", 0.0))
        inside = tree.pathway & (np.abs(tree.x) <= half) & (np.abs(tree.y) <= half)
        bases = np.unique(tree.base[inside])
        tip = tree.pathway & (tree.children == 0)
        for b in bases:
            tips = np.nonzero(tip & (tree.base == b))[0]
            d, _ = finder.query(np.c_[tree.x[tips], tree.y[tips]])
            missing = d > 1e-7
            far = np.maximum(np.abs(tree.x[tips]), np.abs(tree.y[tips]))
            tot["twigs"] += 1
            tot["tips"] += len(tips)
            tot["tips_without_listed_unit"] += int(missing.sum())
            tot["twigs_with_a_tip_without_unit"] += int(missing.any())
            tot["twigs_with_a_tip_outside_field_and_margin"] += int((far > margin).any())
            tot["farthest_tip_mm"] = max(tot["farthest_tip_mm"], float(far.max()))
    tot["units_reach_mm"] = [round(min(tot["units_reach_mm"]), 2), round(max(tot["units_reach_mm"]), 2)]
    out[design] = tot
    print(design, tot)
(HERE / "work" / "t3_reach.json").write_text(json.dumps(out, indent=1) + "\n")
