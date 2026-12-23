"""spec_7.json: the bed less combed, thinner ends, the tuned camera, on three eyes, beside the best before."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "mine" / "pictures"
spec = json.loads((HERE / "spec_2.json").read_text(encoding="utf-8"))
spec.update({"seed": 20261229, "readers": 8})
spec["eyes"] = {
    "6001": {"kb_e": "kb_e_band_p", "na_a": "na_a_v_band_v", "na_b": "na_b_v_band_v", "na_c": "na_c_v_band_v"},
    "2002": {"kb_e": "e2002_kb_e_band_p", "na_a": "e2002_na_a_band_v", "na_b": "e2002_na_b_band_v", "na_c": "e2002_na_c_band_v"},
    "2005": {"kb_e": "e2005_kb_e_band_p", "na_a": "e2005_na_a_band_v", "na_b": "e2005_na_b_band_v", "na_c": "e2005_na_c_band_v"},
}
for variants in spec["eyes"].values():
    for v, name in variants.items():
        variants[v] = str(P / f"{name}__device.png")
        assert Path(variants[v]).is_file(), variants[v]
(HERE / "spec_7.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
