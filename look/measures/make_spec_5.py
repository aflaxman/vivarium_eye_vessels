"""spec_5.json: strands that stray on their own, vessels that run out, on three eyes, beside the best before."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "mine" / "pictures"
spec = json.loads((HERE / "spec_2.json").read_text(encoding="utf-8"))
spec.update({"seed": 20261227, "readers": 6})
spec["eyes"] = {}
for eye, before, now in (("6001", "hc_a_k15_d", ""), ("2002", "e2002_hc_a_d", "e2002_"), ("2005", "e2005_hc_a_d", "e2005_")):
    spec["eyes"][eye] = {
        "hc_a": str(P / f"{before}_band_p__device.png"),
        "jd_a": str(P / f"{now}jd_a_d_band_s__device.png"),
        "jd_b": str(P / f"{now}jd_b_d_band_s__device.png"),
        "ja_a": str(P / f"{now}ja_a_d_band_s__device.png"),
    }
for variants in spec["eyes"].values():
    for path in variants.values():
        assert Path(path).is_file(), path
(HERE / "spec_5.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
