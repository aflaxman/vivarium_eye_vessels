"""What the two eyes that the package's tests pin (tests/test_retina_engine.py: seed 11 on the coarse plexus and
with the defaults) would be under a variant: the numbers of THE_EYE_OF_THE_SEED and THE_DEFAULT_EYE_OF_THE_SEED.

    py.sh code/pins.py VARIANT [VARIANT ...]  -> work/pins.json (and printed)
"""
import json
import sys
from pathlib import Path

import numpy as np

from vivarium_eye_vessels.retina import ARTERY, VEIN, network, plexus

HERE = Path(__file__).resolve().parent.parent
COARSE = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
PINNED = {
    "coarse": dict(tissue_sites=3359, steps=201, sum_of_parents_artery=5567835, sum_of_parents_vein=5513037, arterial_flow_at_the_root=559.068649514220, branch_points=2750, terminals=2780, nodes=40173, vessel_length_mm=2789.64384057),
    "default": dict(steps=217, branch_points=3499, terminals=3533, nodes=60377, vessel_length_mm=3396.98641510),
}
out_path = HERE / "work" / "pins.json"
out = json.loads(out_path.read_text()) if out_path.exists() else {"pinned_by_the_tests": PINNED}
for name in sys.argv[1:]:
    variant = json.loads((HERE / "variants" / f"{name}.json").read_text())
    out[name] = {}
    for label, extra in (("coarse", COARSE), ("default", {})):
        params = {**(variant.get("plexus") or {}), **extra}
        state = plexus.run(11, params)
        nodes = network.vessel_network(state, 11, variant.get("geometry") or None)
        size = network.summary(nodes)
        trees = state["trees"]
        x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
        lum = 2000 * nodes["radius"].to_numpy(float)
        far = np.hypot(x, y) > 2.6
        got = dict(tissue_sites=int(len(state["pts"])), steps=int(state["step"]), sum_of_parents_artery=int(trees[ARTERY].par.sum()), sum_of_parents_vein=int(trees[VEIN].par.sum()),
                   arterial_flow_at_the_root=float(trees[ARTERY].flow[trees[ARTERY].root]), branch_points=int(size["branch_points"]), terminals=int(size["terminals"]), nodes=int(len(nodes)),
                   vessel_length_mm=float(size["length_mm"]), shared_edges_left=int(state["shared_edges_left"]))  # fmt: skip
        got["same_as_pinned"] = {k: (abs(got[k] - v) <= (3 if k == "nodes" else 1e-7 * abs(v) if isinstance(v, float) else 0)) for k, v in PINNED[label].items()}
        out[name][label] = got
        print(name, label, json.dumps(got), flush=True)
    out_path.write_text(json.dumps(out, indent=1) + "\n")
