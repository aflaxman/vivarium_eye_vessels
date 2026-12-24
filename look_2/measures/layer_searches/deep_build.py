"""A whole field by the prototype that lays the deep bed in lines (src_c): python deep_build.py EYE OUT [NAME=VALUE ...] (numbers of the rule; amount; v3)"""
import json, pickle, sys, time, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2/src_c", str(Path(__file__).resolve().parent)]
import numpy as np
from vivarium_eye_vessels.retina import capillaries, lines, network, places, side_trees, wiring, interchange
C = Path(__file__).resolve().parent.parent
for k, v in {"MEND_FEET": 2, "MEND_WALLS": 1, "TIED_ARTERY": 0.0, "FREE_ARTERY": 0.036}.items():
    setattr(lines, k, v)
for k, v in {"MEND_OTHERS": 1, "MEND_MATES": 1, "MEND_ASIDE": 1}.items():
    setattr(side_trees, k, v)
wiring.MEND_TURN, wiring.LEAVES_MOST_DEG, wiring.STEP_UM_PER_MM, wiring.TURNED, capillaries.NEAR = 1, 125.0, 12.0, 0.10, 0.6
e, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(exist_ok=True); given = dict(a.split("=") for a in sys.argv[3:]); num = lambda s: tuple(float(v) for v in s.split(",")) if "," in s else float(s)
rule = dict(amount=0.85, uneven=0.38, distance_sd=0.40, level=0.35, steer=3.0, steer_uneven=0.6, steer_wall=2.0, steer_wall_mm=0.15, smooth=0.08, sight=0.9, way_lumen=1.2, lean=0.0, wander_deg=24.0, wander_lengths=(0.27, 0.6), wiggle_deg=27.0, around=0.4, edge_level=0.15, left_out=0.05, left_out_most=0.0,
            join_share=0.45, join_mm=0.05, lumen=0.98, lumen_sd=0.22, lumen_held=(0.45, 1.8), rung_mm=0.0, beyond_uneven=0.0)
params = {"side_trees": 1, "halo": 0.8, "margin": 0.2, "v3": 1.45}
for k, v in given.items():
    (params if k in ("v3", "rise_reach", "length_dcp") else rule)[k] = num(v)
if given.get("old") is None:
    places.STARS, capillaries.DEEP_RULE = 1, rule
else:
    rule.pop("old"); params["v3"] = 2.9
p = C / "look3_my" / "eyes" / f"eye_{e}.pkl"; p = p if p.exists() else C / "slice_b_kit" / "reference" / f"eye_{e}.pkl"; s = pickle.loads(p.read_bytes()); began = time.time()
made = capillaries.network(s["state"], s["nodes"], (0.0, 0.0), 3.0, params); print("built in", round(time.time() - began), "s")
nd, sg, meta, grid = made; pickle.dump(made, open(out / f"e{e}.pkl", "wb"))
d = json.loads(json.dumps(meta, default=str)); st = d.get("side_trees", {}); print("deep lines", st.get("deep_lines")); x, y = nd["x"].to_numpy(), nd["y"].to_numpy(); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]); L = np.hypot(np.hypot(x[a] - x[b], y[a] - y[b]), 1000 * 0); at = (np.abs(mx) < 1.5) & (np.abs(my) < 1.5) & (np.hypot(mx, my) > 0.8)
area = 9 - np.pi * 0.64
for bed in (1, 2, 3, 4):
    print("bed", bed, {int(r): round(float(L[at & (sg["bed"] == bed).to_numpy() & (sg["role"] == r).to_numpy()].sum() / area), 2) for r in sorted(set(sg.loc[at & (sg["bed"] == bed).to_numpy(), "role"]))}, "mm per mm2 by role")
