"""The kit of the fourth test with deep pictures: the deep bed in lines and small trees by the package's mended code (settings h6), nine eyes that its searches did not have.  python make_deep_4.py"""
import json, sys
from pathlib import Path
T = Path(__file__).resolve().parent; C = T.parent; sys.path.insert(0, str(T))
import greys2
greys2.AWAY = 75
import make_wholes
keep = T / "port" / "h6"; keep.mkdir(exist_ok=True); simulated = {}
for e in (11, 2002, 2004, 2006, 2008, 101, 102, 103, 104):
    p = keep / f"h6_{e}_deep.png"; p.write_bytes(Path(f"/dev/shm/look2/dv11/h6_{e}.png").read_bytes()); simulated[f"h6_{e}"] = str(p)
real = {n: str(C / "controls_deep" / f"{n}.png") for n in ("sacconi", "singer", "terheyden", "zheng")}
spec = {"seed": 20261321, "readers": 6, "simulated_a_reader": 6, "greys": real["terheyden"], "real": real, "simulated": simulated}
(T / "spec_deep_4.json").write_text(json.dumps(spec, indent=1)); sys.argv = ["make_wholes.py", str(T / "spec_deep_4.json"), str(T / "deep_4")]; make_wholes.main()
