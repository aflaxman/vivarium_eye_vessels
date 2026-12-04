"""Artery / vein / capillary and bed labels against the network itself.

    python [-I -B] av_check.py PROTOTYPE OUT.json

units_fovea3, AngioVue 3 mm, slab of all beds. Truth per pixel: more than half of the pixel is
lumen of an artery (of a vein) and less than a tenth lumen of the other. The label that a
prototype gives for the kind of vessel is read on those pixels.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402

import eng_lib as el  # noqa: E402

NETWORK, PRESET = "units_fovea3", "angiovue_3mm"


def table(label: np.ndarray, truth: dict[str, np.ndarray]) -> dict:
    out = {}
    for name, pixels in truth.items():
        values = label[pixels]
        out[name] = {"pixels": int(pixels.sum()), **{f"labelled_{k}": float((values == k).mean()) if len(values) else float("nan") for k in (0, 1, 2, 3)}}
    return out


def main() -> None:
    prototype, path = sys.argv[1], Path(sys.argv[2])
    nodes, segments, meta = el.load(NETWORK)
    centre = tuple(meta["field"]["centre"])
    layers = el.design_layers(NETWORK, meta)
    result: dict = {"labels": "0 none, 1 artery, 2 vein, 3 capillary"}
    if prototype == "physics":
        oi, lb = el.physics_modules()
        preset = oi.PRESETS[PRESET]
        cache = el.PHYSICS_PROTO / f"response_{preset.name}.json"
        out = oi.render(nodes, segments, layers, preset, centre=centre, seed=1, strengths=oi.Strengths.clean(), slabs=("all",))
        lab = lb.make(out, layers, preset, "all", meta=meta, centre=centre, table=lb.response(preset, cache=cache))
        net = out["net"]
        member = lb.in_slab(net, layers, preset.slabs["all"])
        ones = np.ones(len(net["radius"]), np.uint8)
        order = np.arange(len(net["radius"]))
        cover = {k: lb._reduce(lb._draw(net, member & (net["kind"] == k), 2.0 * net["radius"], ones, order, centre, preset.field_mm, preset.export_px)) for k in (1, 2, 3)}
        kind = lab["kind"]
        result["bed_label_values"] = sorted(int(v) for v in np.unique(lab["bed"]))
    else:
        oi, lb, rz = el.export_modules()
        preset = oi.PRESETS[PRESET]
        scene = oi.Scene(el.flat_depth_nodes(nodes, layers, "ANGIOVUE"), segments, meta, preset)
        shot = oi.render(scene, seed=1, strengths=dict(oi.QUIET))
        lab = lb.labels(scene, shot, fine=False)
        cover = {1: lab["lumen_artery"], 2: lab["lumen_vein"], 3: lab["lumen_capillary"]}
        kind = lab["visible_kind_all"]
        result["centreline_kind_values"] = sorted(int(v) for v in np.unique(lab["centreline_kind"]))
        result["bed_labels"] = sorted(k for k in lab if k.startswith("bed_"))
    truth = {
        "artery": (cover[1] > 0.5) & (cover[2] < 0.1),
        "vein": (cover[2] > 0.5) & (cover[1] < 0.1),
        "capillary_only": (cover[3] > 0.5) & (cover[1] < 0.05) & (cover[2] < 0.05),
        "artery_and_vein_both_over_a_quarter": (cover[1] > 0.25) & (cover[2] > 0.25),
    }
    result["kind"] = table(kind, truth)
    result["_peak_mb"] = el.peak_mb()
    path.write_text(json.dumps(result, indent=1, default=float))
    print(json.dumps(result, indent=1, default=float))


if __name__ == "__main__":
    main()
