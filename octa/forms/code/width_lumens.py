"""A lumen for every traced stretch from the width of its own ridge (layouts.width_lumens): the curve, a test
on planted lumens, and the layouts made with it.

    run.sh width_lumens.py curve               -> out/width_curve.json
    run.sh width_lumens.py test                -> out/test_width_lumens.json
    run.sh width_lumens.py apply SET KIND      -> layouts of the kind KIND_w (ROSE-1: restricted), out/width_lumens_SET__KIND.json (numbers)

curve: straight vessels of known lumen, 20 px apart, rendered under the base form (four seeds), with the
preset's blur and with smooth_px + 0.2 px; the width of each by `layouts.stretch_widths`; the excess over the
vessel of 6.5 um. test: real layouts (Giarratano hand, OCTAGON self) with a quarter of their thin stretches
given lumens of 10, 14, 18 or 24 um, rendered with the preset's blur and with 0.2 px more, and the lumens that
`width_lumens` reads back from the rendering with the curve of the preset's blur.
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

LUMENS = [6.5, 8.0, 10.0, 12.0, 15.0, 18.0, 22.0, 26.0, 30.0]
SETS = {"angiovue_3mm": "giarratano", "triton_3mm": "octagon"}
PATH = C.OUT / "width_curve.json"


def curve_of(device: str) -> dict:
    return json.loads(PATH.read_text())[device]["preset blur"]


def make_curve() -> None:
    out = {}
    for device, name in SETS.items():
        p = 200
        rows = 12.0 + 20.0 * np.arange(len(LUMENS)) + 0.3
        lay = F.Layout(p, np.full(len(rows), -2.0), rows, np.full(len(rows), p + 2.0), rows, np.array(LUMENS), np.maximum(50.0, np.array(LUMENS) / 2 + 5), {},
                       {"wide": np.zeros(len(rows), dtype=bool), "stretch": np.arange(len(rows))})
        scene = F.layout_scene(lay, device, rules=(C.BASE[device].looks,))
        um = scene.device.pitch_um
        display = C.display_of(name)
        out[device] = {}
        for label, shown in (("preset blur", display), ("smooth_px + 0.2", replace(display, smooth_px=scene.device.smooth_px + 0.2))):
            w = np.nanmean([L.stretch_widths(lay, F.acquire(scene, C.BASE[device], seed, shown)["image"], um) for seed in (1, 2, 3, 4)], axis=0)
            out[device][label] = {"lumen_um": LUMENS, "ridge_um": w.tolist(), "excess_um": (w - w[0]).tolist()}
            print(device, label, "ridge", np.round(w, 1).tolist(), "excess", np.round(w - w[0], 1).tolist(), flush=True)
    PATH.write_text(json.dumps(out, indent=1) + "\n")


def test() -> None:
    result = {}
    for device, name in SETS.items():
        kind = "hand" if name == "giarratano" else "self"
        curve = curve_of(device)
        display = C.display_of(name)
        for label, add in (("preset blur", 0.0), ("smooth_px + 0.2", 0.2)):
            planted, read = [], []
            for n, item in enumerate(L.items(name, "fit")[: 6 if name == "giarratano" else 2]):
                lay = L.load_layout(L.layout_path(name, item["key"], kind))
                lay = L.change_capillary(lay, L.CAPILLARY_UM)
                stretch, wide = lay.per_piece["stretch"], lay.per_piece["wide"]
                length = np.hypot(lay.bx - lay.ax, lay.by - lay.ay)
                count = int(stretch.max()) + 1
                total = np.bincount(stretch, weights=length, minlength=count)
                rng = np.random.default_rng([20261203, n])
                truth = np.where((rng.random(count) < 0.25) & (total >= 6.0), rng.choice([10.0, 14.0, 18.0, 24.0], size=count), L.CAPILLARY_UM)
                lumen = np.where(wide, lay.lumen_um, truth[stretch])
                scene = F.layout_scene(lay.with_lumen(lumen, np.maximum(L.DEPTH_UM, 0.5 * lumen + 5.0)), device, rules=(C.BASE[device].looks,))
                shown = replace(display, smooth_px=scene.device.smooth_px + add)
                picture = F.acquire(scene, C.BASE[device], 1, shown)["image"]
                back = L.width_lumens(lay, picture, item["um"], curve)
                thin = ~wide & (total[stretch] >= 6.0)
                planted.append(lumen[thin])
                read.append(back.lumen_um[thin])
            planted, read = np.concatenate(planted), np.concatenate(read)
            rows = {}
            for value in (6.5, 10.0, 14.0, 18.0, 24.0):
                sel = planted == value
                rows[str(value)] = {"pieces": int(sel.sum()), "read_median": float(np.median(read[sel])), "read_p25": float(np.percentile(read[sel], 25)), "read_p75": float(np.percentile(read[sel], 75)), "share_read_as_capillary": float(np.mean(read[sel] <= 6.5 + 1e-6)), "share_read_over_9um": float(np.mean(read[sel] > 9.0))}
            result[f"{device}, {label}"] = rows
            print(device, label, {k: (round(v["read_median"], 1), round(v["share_read_as_capillary"], 2), round(v["share_read_over_9um"], 2)) for k, v in rows.items()}, flush=True)
    (C.OUT / "test_width_lumens.json").write_text(json.dumps(result, indent=1) + "\n")


def apply(name: str, kind: str) -> None:
    device = C.EXPORT[name][0]
    curve = curve_of(device)
    rows = []
    for item in L.items(name):
        lay = L.load_layout(L.layout_path(name, item["key"], kind))
        new = L.width_lumens(lay, L.rd.read_grey(item["slabs"]["superficial"]), item["um"], curve)
        L.save_layout(L.layout_path(name, item["key"], kind + "_w"), new)
        thin = ~new.per_piece["wide"]
        length = np.hypot(new.bx - new.ax, new.by - new.ay)[thin]
        lumen = new.lumen_um[thin]
        rows.append({"key": item["key"], "part": item["part"], "typical_ridge_um": new.what.get("typical_ridge_um"), "share_of_thin_length_over_9um": float(length[lumen > 9].sum() / length.sum()), "share_over_15um": float(length[lumen > 15].sum() / length.sum()),
                     "share_over_25um": float(length[lumen > 25].sum() / length.sum()), "mean_lumen_of_thin_um": float((length * lumen).sum() / length.sum())})
    (C.OUT / f"width_lumens_{name}__{kind}.json").write_text(json.dumps(rows, indent=1) + "\n")
    med = lambda k: float(np.median([r[k] for r in rows if r[k] is not None]))  # noqa: E731
    print(f"{name} {kind}: {len(rows)} layouts; typical ridge {med('typical_ridge_um'):.1f} um; of the thin length over 9 um {med('share_of_thin_length_over_9um'):.3f}, over 15 um {med('share_over_15um'):.3f}, over 25 um {med('share_over_25um'):.3f}; mean lumen of thin lines {med('mean_lumen_of_thin_um'):.2f} um")


if __name__ == "__main__":
    if sys.argv[1] == "curve":
        make_curve()
    elif sys.argv[1] == "test":
        test()
    else:
        apply(sys.argv[2], sys.argv[3])
