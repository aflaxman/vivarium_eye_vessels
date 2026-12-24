"""The kit of the third test with deep pictures: hubs with small trees and lines between them, at the centre of the search d2 (deep_centre_2.json), nine eyes that the search did not have.  python make_deep_3.py"""
import json, sys
from pathlib import Path
T = Path(__file__).resolve().parent; C = T.parent
sys.path.insert(0, str(C / "look2p")); sys.path.insert(0, str(T))
import deep_search as s
from deep_fit import rms, targets
from deep_ring import ring
import numpy as np
x = json.loads((C / "look2p" / "deep_centre_2.json").read_text()); own = Path("/dev/shm/look2/deep_3"); own.mkdir(exist_ok=True); simulated = {}; m, sd, groups = targets()
for e in (103, 108, 112, 116, 120, 126, 130, 134, 138):
    p = own / f"e{e}.png"
    if not p.exists():
        pic, _ = s.one(e, x, 40 + e, p); v = s.numbers(pic, p); v["ring"] = ring(pic); print(e, "mean", round(float(np.mean([rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups])), 2), flush=True)
    simulated[f"d3_{e}"] = str(p)
import greys2
greys2.AWAY = 75
import make_wholes
real = {n: str(C / "controls_deep" / f"{n}.png") for n in ("sacconi", "singer", "terheyden", "zheng")}
spec = {"seed": 20261303, "readers": 6, "simulated_a_reader": 6, "greys": real["terheyden"], "real": real, "simulated": simulated}
(T / "spec_deep_3.json").write_text(json.dumps(spec, indent=1)); sys.argv = ["make_wholes.py", str(T / "spec_deep_3.json"), str(T / "deep_3")]; make_wholes.main()
