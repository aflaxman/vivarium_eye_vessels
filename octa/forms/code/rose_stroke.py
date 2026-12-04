"""What a ROSE-1 stroke marked by area says of the vessel under it: the width of the hand's thick stroke beside
the half-height width of the same vessel in the picture (the judge's wide mask), on the fit scans.

    run.sh rose_stroke.py      -> out/rose_stroke.json (numbers only)
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import layouts as L  # noqa: E402

diff, hand_w, judge_w, share = [], [], [], []
for item in L.items("rose1", "fit"):
    um = item["um"]
    picture = L.rd.read_grey(item["slabs"]["superficial"]).astype(float)
    labels = L.rose_labels(item["key"])
    thick = labels["thick"]
    wide = L.ms.wide_vessels(picture, um, L.rd.valid_mask("angiovue_3mm", picture.shape))
    if wide is None:
        continue
    w_judge = L.local_width_px(wide["mask"], wide["skeleton"]) * um
    sk_hand = L.skeletonize(thick)
    w_hand = L.local_width_px(thick, sk_hand) * um
    near = ndi.distance_transform_edt(~sk_hand, return_distances=True, return_indices=True)
    rows, cols = np.nonzero(wide["skeleton"])
    ok = near[0][rows, cols] <= 2.0
    share.append(float(ok.mean()))
    a = w_judge[rows[ok], cols[ok]]
    b = w_hand[near[1][0][rows[ok], cols[ok]], near[1][1][rows[ok], cols[ok]]]
    diff += (b - a).tolist()
    hand_w += b.tolist()
    judge_w += a.tolist()
diff, hand_w, judge_w = np.array(diff), np.array(hand_w), np.array(judge_w)
out = {"scans": len(share), "wide_skeleton_pixels": int(len(diff)), "share_of_the_judges_wide_skeleton_within_2px_of_a_thick_stroke": float(np.mean(share)),
       "hand_stroke_um_median": float(np.median(hand_w)), "judge_half_height_um_median": float(np.median(judge_w)), "hand_minus_judge_um": {"median": float(np.median(diff)), "p25": float(np.percentile(diff, 25)), "p75": float(np.percentile(diff, 75))},
       "thick_stroke_um_all": {"p10": None, "median": None, "p90": None}}
(C.OUT / "rose_stroke.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))
