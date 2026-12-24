"""The kit of the first test with deep pictures: four published ones of healthy eyes and nine eyes of the forty (none used to set the deep numbers) with the new top and noise of the
deep slab.  python make_deep_1.py    Pictures of ours go to /dev/shm/look2/deep_1/, the kit to deep_1/ here."""
import json, sys
from pathlib import Path
T = Path(__file__).resolve().parent; C = T.parent
sys.path.insert(0, str(C / "look2p")); sys.path.insert(0, str(T))
import deep_noise as d
import greys2
greys2.AWAY = 75
import make_wholes
import numpy as np
from PIL import Image
now = {"offset": 0.02, "scale": 0.038, "corr_fast_px": 0.80, "corr_slow_px": 0.64, "top": 16.0, "gain": 1.0, "residue": 0.08}
own = Path("/dev/shm/look2/deep_1"); own.mkdir(exist_ok=True); simulated = {}
for e in (102, 106, 108, 110, 114, 116, 120, 124, 130):
    p = own / f"e{e}.png"
    if not p.exists():
        d.nets[e] = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); Image.fromarray(d.picture(e, now, 20 + e)).save(p); del d.nets[e]
    simulated[f"d1_{e}"] = str(p)
real = {n: str(C / "controls_deep" / f"{n}.png") for n in ("sacconi", "singer", "terheyden", "zheng")}
spec = {"seed": 20261301, "readers": 6, "simulated_a_reader": 6, "greys": real["terheyden"], "real": real, "simulated": simulated}
(T / "spec_deep_1.json").write_text(json.dumps(spec, indent=1)); sys.argv = ["make_wholes.py", str(T / "spec_deep_1.json"), str(T / "deep_1")]; make_wholes.main()
