"""Is the real ridge wider than the rendered one because of blur, or because of what the layout holds?

    run.sh edge_check.py [eyes=6]      -> out/edge_check.json

More smoothing after the merge widens a capillary's ridge AND softens the edge of a wide vessel; a wider lumen
of the traced lines (or two capillaries under one line) widens the ridge and leaves the edge alone. So the
edge of wide vessels (the judge's 10 to 90 % rise, which `smooth_px` was once fitted on) says which it is. On
the first OCTAGON fit eyes: the real picture, the rendered base, the base with smooth_px + 0.2 px, and the
base with every thin line a lumen of 9 um.
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import forms as F  # noqa: E402
import layouts as L  # noqa: E402

ms, rd = L.ms, L.rd


def read(img: np.ndarray, um: float, device: str) -> dict:
    img = np.asarray(img, dtype=float)
    valid = rd.valid_mask(device, img.shape)
    wide = ms.wide_vessels(img, um, valid)
    if wide is None:
        return {}
    m = ms.wide_vessel_measures(img, um, valid, wide)
    exclude = ms.ndi.distance_transform_edt(~wide["mask"]) * um < 30.0
    exclude[:4] = exclude[-4:] = True
    exclude[:, :4] = exclude[:, -4:] = True
    t = ms.thin_vessel_measures(img, um, valid, wide["V"], exclude)
    return {"wide_edge_10_90_um": m.get("wide_edge_10_90_um"), "wide_fwhm_um": m.get("wide_fwhm_um"), "wide_pieces": m.get("wide_pieces"), "ridge_fwhm_um": t.get("ridge_fwhm_um"), "ridge_over_V": t.get("ridge_brightness_rel")}


def main() -> None:
    eyes = int(dict(a.split("=") for a in sys.argv[1:]).get("eyes", 6))
    name, device = "octagon", "triton_3mm"
    display = C.display_of(name)
    base = C.BASE[device]
    rows: dict = {"real": [], "base": [], "blur+ (smooth_px + 0.2)": [], "thin lines 9 um": []}
    for item in L.items(name, "fit")[:eyes]:
        layout = L.load_layout(L.layout_path(name, item["key"], "self"))
        rows["real"].append(read(rd.read_grey(item["slabs"]["superficial"]), item["um"], device))
        scene = F.layout_scene(layout, device, rules=(base.looks,))
        rows["base"].append(read(F.acquire(scene, base, 1, display)["image"], item["um"], device))
        rows["blur+ (smooth_px + 0.2)"].append(read(F.acquire(scene, base, 1, replace(display, smooth_px=scene.device.smooth_px + 0.2))["image"], item["um"], device))
        fat = F.layout_scene(L.change_capillary(layout, 9.0), device, rules=(base.looks,))
        rows["thin lines 9 um"].append(read(F.acquire(fat, base, 1, display)["image"], item["um"], device))
        print(item["key"], flush=True)
    out = {}
    for case, found in rows.items():
        out[case] = {k: float(np.median([r[k] for r in found if r.get(k) is not None])) for k in ("wide_edge_10_90_um", "wide_fwhm_um", "ridge_fwhm_um", "ridge_over_V")}
        print(case, {k: round(v, 2) for k, v in out[case].items()})
    (C.OUT / "edge_check.json").write_text(json.dumps({"eyes": eyes, "medians": out, "rows": rows}, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
