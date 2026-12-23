"""spec_whole_1.json: four real prints of 3 mm, and na_a, pa_a, kb_e and the package on three eyes."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "mine" / "pictures"
old = json.loads((HERE / "spec_2.json").read_text(encoding="utf-8"))
real = {n: old["real"][n] for n in ("sacconi", "singer", "terheyden", "zheng")}
simulated = {}
for eye, e in (("6001", ""), ("2002", "e2002_"), ("2005", "e2005_")):
    simulated[f"na_a_{eye}"] = str(P / f"{e or ''}{'na_a_band_v' if e else 'na_a_v_band_v'}__device.png")
    simulated[f"pa_a_{eye}"] = str(P / f"{e}pa_a_band_v__device.png")
    simulated[f"kb_e_{eye}"] = str(P / f"{e}kb_e_band_p__device.png")
for path in simulated.values():
    assert Path(path).is_file(), path
spec = {"seed": 20261231, "readers": 6, "simulated_a_reader": 6, "greys": old["greys"], "real": real, "simulated": simulated}
(HERE / "spec_whole_1.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
