"""spec_3.json: the six makers' final networks and two versions of mine, all through camera band_g."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "mine" / "pictures"
spec = json.loads((HERE / "spec_2.json").read_text(encoding="utf-8"))
spec.update({"seed": 20261225, "readers": 8})
MAKERS = ("joins", "trees", "from_the_pictures", "one_rule", "own_vessels", "neighbourhoods")
spec["eyes"] = {
    eye: {
        **{f"maker_{m}": str(P / f"mk_{eye}_maker_{m}__thin.png") for m in MAKERS},
        "ff_a": str(P / f"{'' if eye == '6001' else 'e2001_'}ff_a_band_g__thin.png"),
        "ff_a_dim35": str(P / f"{'' if eye == '6001' else 'e2001_'}ff_a_dim35_band_g__device.png"),
    }
    for eye in ("6001", "2001")
}
(HERE / "spec_3.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
