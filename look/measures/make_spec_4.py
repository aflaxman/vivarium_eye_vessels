"""spec_4.json: the less tidy versions on three eyes, as nominal and as drawn scans, beside two known kinds."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "mine" / "pictures"
spec = json.loads((HERE / "spec_2.json").read_text(encoding="utf-8"))
spec.update({"seed": 20261226, "readers": 6})
spec["eyes"] = {
    "6001": {
        "hc_a": str(P / "hc_a_k15_d_band_p__device.png"), "hc_c": str(P / "hc_c_k15_d_band_p__device.png"),
        "hc_a_scan": str(P / "hc_a_scan_6001__device.png"), "hc_a_thin": str(P / "hc_a_k15_d_band_p__thin.png"),
        "ff_a_dim35": str(P / "ff_a_dim35_band_g__device.png"),
    },
    "2002": {
        "hc_a": str(P / "e2002_hc_a_d_band_p__device.png"), "hc_c": str(P / "e2002_hc_c_d_band_p__device.png"),
        "hc_a_scan": str(P / "hc_a_scan_2002__device.png"), "hc_a_thin": str(P / "e2002_hc_a_d_band_p__thin.png"),
    },
    "2005": {
        "hc_a": str(P / "e2005_hc_a_d_band_p__device.png"), "hc_c": str(P / "e2005_hc_c_d_band_p__device.png"),
        "hc_a_scan": str(P / "hc_a_scan_2005__device.png"), "hc_a_thin": str(P / "e2005_hc_a_d_band_p__thin.png"),
    },
    "2001": {"ff_a_dim35": str(P / "e2001_ff_a_dim35_band_g__device.png")},
}
(HERE / "spec_4.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
