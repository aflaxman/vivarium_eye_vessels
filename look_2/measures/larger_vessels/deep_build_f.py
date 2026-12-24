"""A whole field by my copy of the mended package with the deep bed in lines: python deep_build_f.py EYE OUT.pkl [NAME=VALUE ...]"""
import json, pickle, sys, time, warnings
warnings.filterwarnings("ignore"); sys.path.insert(0, "/dev/shm/look2/src_f")
from pathlib import Path
import numpy as np
from vivarium_eye_vessels.retina import capillaries, interchange
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"); e, out = sys.argv[1], sys.argv[2]
num = lambda s: tuple(float(v) for v in s.split(",")) if "," in s else float(s); params = {"side_trees": 1, **{k: num(v) for k, v in (a.split("=") for a in sys.argv[3:])}}
p = C / "look3_my" / "eyes" / f"eye_{e}.pkl"; p = p if p.exists() else C / "slice_b_kit" / "reference" / f"eye_{e}.pkl"; s = pickle.loads(p.read_bytes()); t = time.time()
made = capillaries.network(s["state"], s["nodes"], (0.0, 0.0), 3.0, params); print("built in", round(time.time() - t), "s"); nd, sg, meta, grid = made; interchange.validate(*made); pickle.dump(made, open(out, "wb"))
st = json.loads(json.dumps(meta, default=str)).get("side_trees", {}); print("crowns", st.get("crowns")); print("deep lines", st.get("deep_lines")); print("removed", {k: v for k, v in json.loads(json.dumps(meta, default=str)).items() if "remov" in k})
x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); r = np.hypot(x[a] + x[b], y[a] + y[b]) / 2; L = np.hypot(x[a] - x[b], y[a] - y[b]); at = (r > 0.7) & (r < 1.4); A = np.pi * (1.4**2 - 0.7**2)
for bed in (1, 2, 3, 4):
    k = at & (sg["bed"] == bed).to_numpy(); print("bed", bed, {int(q): round(float(L[k & (sg["role"] == q).to_numpy()].sum() / A), 2) for q in sorted(set(sg.loc[k, "role"]))}, round(float(L[k].sum() / A), 2), "mm per mm2")
