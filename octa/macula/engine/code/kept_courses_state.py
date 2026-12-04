"""Do the vessels that a fundus photograph shows keep their courses and their flows under a variant? Read from
the growth STATES (the parent pointers of the two trees themselves), for the eyes whose states are kept
(work/eyes/NAME/eye<seed>.pkl; the eyes of the OCTA step).

    py.sh code/kept_courses_state.py BASE VARIANT SEED [SEED ...]   -> work/kept_state__VARIANT.json (and printed)

code/kept_courses.py reads the same from node tables of eight eyes, but there the vessel geometry moves the foot
of a side branch along its trunk by the calibres, so a channel can read as another although the tree is the
same: its shares of "same channel" are lower bounds. This script is exact, on fewer eyes.
A channel that a photograph shows: flow of 0.485 mm2 and more in the unchanged eye. By distance of its tissue
site from the fovea: how many; the share with the same parent site in the variant; the share that still
carries 0.485 mm2 and more; the lumen ratio (variant over unchanged, by the engine's calibre law) of those that
keep their parent: median, 5th and 95th percentile, share within 1 %; and the channels of 0.485 mm2 and more
that only the variant has.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

from vivarium_eye_vessels.retina import geometry

HERE = Path(__file__).resolve().parent.parent
VISIBLE = 0.485
ZONES = (("within 1.5 mm", 0.0, 1.5), ("1.5 to 2.4 mm", 1.5, 2.4), ("2.4 to 4 mm", 2.4, 4.0), ("beyond 4 mm", 4.0, 1e9))
base_name, name, seeds = sys.argv[1], sys.argv[2], [int(a) for a in sys.argv[3:]]
g = geometry.parameters(None)
rows = {zone: dict(n=0, same=0, shown=0, new=0, ratios=[]) for zone, _, _ in ZONES}
for seed in seeds:
    states = []
    for n in (base_name, name):
        with open(HERE / "work" / "eyes" / n / f"eye{seed}.pkl", "rb") as handle:
            states.append(pickle.load(handle)[0])
    a, b = states
    assert np.array_equal(a["pts"], b["pts"])
    dist = np.hypot(a["pts"][:, 0], a["pts"][:, 1])
    for kind in (1, 2):
        ta, tb = a["trees"][kind], b["trees"][kind]
        seen = (ta.flow >= VISIBLE) & (ta.par >= 0)
        for zone, lo, hi in ZONES:
            sel = seen & (dist >= lo) & (dist < hi)
            same = sel & (tb.par == ta.par)
            rows[zone]["n"] += int(sel.sum())
            rows[zone]["same"] += int(same.sum())
            rows[zone]["shown"] += int((same & (tb.flow >= VISIBLE)).sum())
            rows[zone]["new"] += int(((tb.flow >= VISIBLE) & (tb.par >= 0) & ~seen & (dist >= lo) & (dist < hi)).sum())
            rows[zone]["ratios"] += (geometry.diameter_um(tb.flow[same], kind, g) / geometry.diameter_um(ta.flow[same], kind, g)).tolist()
out = {}
print(f"{name} against {base_name}, eyes {seeds}: channels of 0.485 mm2 and more of the unchanged eye, from the trees themselves")
print("| distance of the site from the fovea | such channels | same parent in the variant | same parent and still 0.485 mm2 and more | lumen ratio of those with the same parent: median (5th to 95th percentile) | within 1 % | channels of 0.485 mm2 and more that only the variant has |")
print("|---|---|---|---|---|---|---|")
for zone, _, _ in ZONES:
    r = rows[zone]
    q = np.array(r["ratios"]) if r["ratios"] else np.array([np.nan])
    out[zone] = dict(channels=r["n"], share_same_parent=r["same"] / max(r["n"], 1), share_still_visible=r["shown"] / max(r["n"], 1), lumen_ratio_median=float(np.median(q)), lumen_ratio_p5=float(np.percentile(q, 5)), lumen_ratio_p95=float(np.percentile(q, 95)), share_within_1_percent=float(np.mean(np.abs(q - 1) <= 0.01)), new_visible_channels=r["new"])
    o = out[zone]
    print(f"| {zone} | {o['channels']} | {o['share_same_parent']:.4f} | {o['share_still_visible']:.4f} | {o['lumen_ratio_median']:.3f} ({o['lumen_ratio_p5']:.3f} to {o['lumen_ratio_p95']:.3f}) | {o['share_within_1_percent']:.3f} | {o['new_visible_channels']} |")
(HERE / "work" / f"kept_state__{name}.json").write_text(json.dumps({"base": base_name, "variant": name, "seeds": seeds, "zones": out}, indent=1) + "\n")
