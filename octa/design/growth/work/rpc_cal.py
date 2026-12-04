import sys, json, pickle
from pathlib import Path
import numpy as np
import measure
from make_network import make
G = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/growth")
state, _ = pickle.load(open(G / "cache/eye57.pkl", "rb"))
d = state["anat"]["disc"]
for gap in [float(v) for v in sys.argv[1:]]:
    make(57, (float(d[0]), float(d[1])), 3.0, str(G / "work/t57_disc"), str(G / "cache"), verbose=False, params=dict(rpc_gap=gap))
    net = measure.Net(G / "work/t57_disc")
    r = measure.radial_capillaries(net, G / "cache")
    print("gap", gap, {k: round(v["mm_per_mm2"], 1) for k, v in r["length_per_area_against_layer_thickness"].items()}, "spacing", {k: round(v, 1) if isinstance(v, float) else v for k, v in r["spacing_on_the_projection_um"].items()})
