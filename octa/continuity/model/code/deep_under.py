"""Is a deep line dimmer where a superficial line lies over it? (does the removal of projections cut the deep lines?)

For the deep picture of a scan: its crest pixels in the ring (the colleague's crests, at 0.2 W of the deep
picture and more); for each the deep brightness (smoothed 0.5 px, over the deep picture's 99th percentile) and
the superficial brightness at the same pixel (over the superficial 99th percentile). Reported: the mean deep
brightness of the crest pixels under a dark, a middle and a bright superficial pixel (under 0.25, 0.25 to
0.45, above 0.45 W), the share of each class, and the rank correlation of the two over the crest pixels.
A removal that subtracts or blanks under superficial flow gives a falling row and a negative correlation;
a residue of the projection a rising one.

    python deep_under.py [N]      -> out/deep_under.json (OCTAGON, Triton 3 mm; and the renderings on disk)
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orient  # noqa: E402

cm, pc, rd = orient.cm, orient.pc, orient.rd


def measure(sup: np.ndarray, deep: np.ndarray, um: float, device: str) -> dict:
    reg = pc.regions(sup, um, device)
    ws, wd = cm.white(sup), cm.white(deep)
    c = cm.crests(deep, um, reg["ring"], wd)
    pick = c["crest"] & (c["brightness"] >= 0.2 * wd)
    d = c["brightness"][pick] / wd
    s = ndi.gaussian_filter(np.asarray(sup, float), 0.5)[pick] / ws
    out = {"pixels": int(pick.sum()), "rank_correlation": float(spearmanr(s, d)[0])}
    for name, lo, hi in (("dark", 0.0, 0.25), ("middle", 0.25, 0.45), ("bright", 0.45, 9.0)):
        m = (s >= lo) & (s < hi)
        out[f"deep_under_{name}"] = float(d[m].mean()) if m.sum() > 20 else None
        out[f"share_{name}"] = float(m.mean())
        out[f"deep_under_0.3_under_{name}"] = float((d[m] < 0.3).mean()) if m.sum() > 20 else None
    return out


def main() -> None:
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    rows = []
    for item in rd.scans("triton_3mm")[:limit]:
        if "deep" in item["slabs"]:
            rows.append({"set": "real OCTAGON", "key": item["key"], **measure(rd.read_grey(item["slabs"]["superficial"]), rd.read_grey(item["slabs"]["deep"]), item["um"], "triton_3mm")})
    um = rd.UM["triton_3mm"]
    for variant in ("A0", "VLB"):
        for file in sorted((orient.RENDERS / "triton_3mm" / variant).glob("*_6001_3__s1__superficial.png")):
            deep = file.with_name(file.name.replace("superficial", "deep"))
            rows.append({"set": f"chain {variant}", "key": file.name.split("__")[0], **measure(rd.read_grey(file), rd.read_grey(deep), um, "triton_3mm")})
    (orient.OUT / "deep_under.json").write_text(json.dumps(rows, indent=1) + "\n")
    for name in sorted({r["set"] for r in rows}):
        g = [r for r in rows if r["set"] == name]
        med = lambda k: float(np.median([x[k] for x in g if x[k] is not None]))  # noqa: E731
        print(f"{name} (n {len(g)}): deep crest under a dark / middle / bright superficial pixel {med('deep_under_dark'):.3f} / {med('deep_under_middle'):.3f} / {med('deep_under_bright'):.3f} W; shares {med('share_dark'):.2f} / {med('share_middle'):.2f} / {med('share_bright'):.2f}; under 0.3 W: {med('deep_under_0.3_under_dark'):.2f} / {med('deep_under_0.3_under_middle'):.2f} / {med('deep_under_0.3_under_bright'):.2f}; rank correlation {med('rank_correlation'):+.3f}")


main()
