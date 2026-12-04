"""Diagnosis only: the colleague's large2 take-over on the five training eyes that my own reading was applied to (numbers only)."""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v
sys.path.insert(0, str(v.OCTA / "grader" / "code"))
import rules as R
rows = []
for s in v.octa500("train", 28):
    img = 255.0 * s["image"].astype(float)
    theirs, _ = R.rule_large(img)
    mine = mr.rule_large(img)
    a, b = v.skeleton_stats(theirs), v.skeleton_stats(mine)
    rows.append(dict(sid=s["sid"], dice_theirs=v.dice(theirs, s["target"]), dice_mine=v.dice(mine, s["target"]), dice_mine_theirs=v.dice(mine, theirs),
                     fraction_theirs=a["fraction"], fraction_mine=b["fraction"], skeleton_theirs=a["skeleton_mm_per_mm2"], skeleton_mine=b["skeleton_mm_per_mm2"],
                     stroke_theirs=a["stroke_px"], stroke_mine=b["stroke_px"],
                     found_theirs=float((theirs & s["target"]).sum() / s["target"].sum()), right_theirs=float((theirs & s["target"]).sum() / theirs.sum())))
    print({k: (round(x, 3) if not isinstance(x, str) else x) for k, x in rows[-1].items()}, flush=True)
mean = {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if k != "sid"}
print("mean", {k: round(x, 3) for k, x in mean.items()})
(v.OUT / "diag_large.json").write_text(json.dumps(dict(rows=rows, mean=mean), indent=1))
