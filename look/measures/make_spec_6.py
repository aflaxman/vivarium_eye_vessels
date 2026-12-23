"""spec_6.json: branches of every size by one rule, on three eyes, beside the best before."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "mine" / "pictures"
spec = json.loads((HERE / "spec_2.json").read_text(encoding="utf-8"))
spec.update({"seed": 20261228, "readers": 8})
spec["eyes"] = {}
for eye, before, now in (("6001", "hc_a_k15_d", ""), ("2002", "e2002_hc_a_d", "e2002_"), ("2005", "e2005_hc_a_d", "e2005_")):
    spec["eyes"][eye] = {
        "hc_a": str(P / f"{before}_band_p__device.png"),
        **{v: str(P / f"{now}{v}_band_p__device.png") for v in ("kb_a", "kb_b", "kb_d", "kb_e")},
    }
for variants in spec["eyes"].values():
    for path in variants.values():
        assert Path(path).is_file(), path
(HERE / "spec_6.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
