"""spec_8.json: between the two looks, and na_a with single ingredients changed, on three eyes."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "mine" / "pictures"
spec = json.loads((HERE / "spec_2.json").read_text(encoding="utf-8"))
spec.update({"seed": 20261230, "readers": 8})
spec["eyes"] = {}
for eye, e in (("6001", ""), ("2002", "e2002_"), ("2005", "e2005_")):
    spec["eyes"][eye] = {
        "na_a": f"{e}na_a_band_v" if e else "na_a_v_band_v", "na_a_90": f"{e}na_a_90_band_v", "oa_b": f"{e}oa_b_band_v",
        "pa_a": f"{e}pa_a_band_v", "pa_b": f"{e}pa_b_band_v",
    }
for variants in spec["eyes"].values():
    for v, name in variants.items():
        variants[v] = str(P / f"{name}__device.png")
        assert Path(variants[v]).is_file(), variants[v]
(HERE / "spec_8.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
