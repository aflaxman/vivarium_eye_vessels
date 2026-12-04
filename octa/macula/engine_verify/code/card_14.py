"""The package's own anatomy card (vnv.anatomy.anatomy_card) on my fourteen eyes of the default plexus,
unchanged and best variant: the three distances from the fovea to the nearest vessel (any, over 40 um, over
60 um), in DFD and in tolerances from the target.  -> work/card_14.json, printed."""
import json

import numpy as np
import pandas as pd

from common import WORK
from vivarium_eye_vessels.vnv import anatomy

EYES = ["6001", "6002", "6003", "6004", "6005", "6006", "6007", "6008", "7009", "7008", "103", "2001", "11", "0"]
KEYS = ("fovea_to_vessel_dfd", "fovea_to_vessel_gt40um_dfd", "fovea_to_vessel_gt60um_dfd", "centreline_density_per_dfd", "artery_vein_crossings", "run_between_junctions_dfd")
targets = anatomy.targets()
out = {}
for eye in EYES:
    out[eye] = {}
    for mode in ("base", "best"):
        nodes = pd.read_pickle(WORK / "nodes" / f"{eye}__{mode}.pkl")
        card = anatomy.anatomy_card(nodes)
        out[eye][mode] = {k: float(card[k]) for k in KEYS}
        out[eye][mode]["dfd_mm"] = float(card["disc_fovea_distance_mm"])
    print(eye, {k: (round(out[eye]["base"][k], 3), round(out[eye]["best"][k], 3)) for k in KEYS[:3]}, flush=True)
summary = {}
for k in KEYS:
    target, tol = float(targets[k].value), float(targets[k].tolerance)
    a = np.array([out[e]["base"][k] for e in EYES])
    b = np.array([out[e]["best"][k] for e in EYES])
    summary[k] = dict(
        target=target, tolerance=tol, base_mean=float(a.mean()), best_mean=float(b.mean()),
        base_dev=float((a.mean() - target) / tol), best_dev=float((b.mean() - target) / tol),
        base_beyond2=int((np.abs(a - target) > 2 * tol).sum()), best_beyond2=int((np.abs(b - target) > 2 * tol).sum()),
        base_below2=int((a < target - 2 * tol).sum()), best_below2=int((b < target - 2 * tol).sum()),
        base_min=float(a.min()), best_min=float(b.min()), falls=int((b < a).sum()), rises=int((b > a).sum()),
    )
    print(k, summary[k])
(WORK / "card_14.json").write_text(json.dumps(dict(eyes=out, summary=summary), indent=1))
