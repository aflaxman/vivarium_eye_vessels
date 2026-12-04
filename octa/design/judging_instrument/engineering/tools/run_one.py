"""One acquisition with all labels by one prototype on one network; one process per call.

    python [-I -B] run_one.py PROTOTYPE NETWORK PRESET LAYERS SEED OUT_DIR

PROTOTYPE physics | export.  LAYERS design (the network's own layer description through
eng_lib) | asis (the prototype as delivered: raw depths, its own stand-in layer handling).
PRESET is a preset of the prototype by the export prototype's name, or angiovue_4p5mm /
triton_4p5mm (the 6 mm preset of the device with field_mm = 4.5, made with the prototype's own
replace). Appends one JSON line to OUT_DIR/runs.jsonl and writes the pictures as PNG.
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src", str(HERE.parents[2] / "kit")):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import eng_lib as el  # noqa: E402


def label_summary(labels: dict) -> dict:
    out = {}
    for key, value in labels.items():
        if isinstance(value, dict):
            for k2, v2 in value.items():
                out[f"{key}.{k2}"] = _one(v2)
        else:
            out[key] = _one(value)
    return out


def _one(value) -> dict | float | int | str:
    if isinstance(value, np.ndarray):
        v = value.astype(float)
        return {"shape": list(value.shape), "dtype": str(value.dtype), "finite": bool(np.isfinite(v).all()), "nonzero": float((v != 0).mean()), "mean": float(np.nanmean(v)), "max": float(np.nanmax(v)) if v.size else 0.0}
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    return f"{type(value).__name__} of {len(value)}" if hasattr(value, "__len__") else str(type(value).__name__)


def main() -> None:
    prototype, network, preset_name, how, seed, out_dir = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), Path(sys.argv[6])
    out_dir.mkdir(parents=True, exist_ok=True)
    record = {"prototype": prototype, "network": network, "preset": preset_name, "layers": how, "seed": seed, "load_start": el.load_average(), "available_mb_start": el.available_mb()}
    clock = el.Clock()
    try:
        nodes, segments, meta = el.load(network, raw=(how == "asis"))
        record["depth_minus_lowered"] = bool("lowered" in nodes and how != "asis")
        record["segments_in_table"] = int(len(segments))
        record["load_s"] = clock.lap()[0]
        centre = tuple(meta["field"]["centre"])
        device = el.DEVICE[preset_name.split("_")[0]]
        tag = f"{prototype}__{network}__{preset_name}__{how}__s{seed}"
        if prototype == "physics":
            oi, lb = el.physics_modules()
            if preset_name.endswith("4p5mm"):
                base = oi.PRESETS[el.PHYSICS_PRESET.get(preset_name.replace("4p5mm", "6mm"), preset_name.replace("4p5mm", "6mm"))]
                preset = oi.replace(base, name=preset_name, field_mm=4.5)
            else:
                preset = oi.PRESETS[el.PHYSICS_PRESET.get(preset_name, preset_name)]
            layers = el.physics_layers(oi, network, meta, how)
            record["layer_model"] = getattr(layers, "source", "prototype LayerModel with a pit inside the zone")
            record["layers_s"] = clock.lap()[0]
            # the response table of the labels first, one rendering at a time (el.safe_response), so that
            # a stale cache does not put three renderings into memory at once
            cache = el.PHYSICS_PROTO / f"response_{preset.name}.json"
            table, computed = el.safe_response(oi, lb, preset, cache)
            record["response_table_s"], record["response_table_cpu_s"] = clock.lap()
            record["response_table_computed"] = bool(computed)
            record["response_table_peak_mb"] = el.peak_mb()
            record["peak_counter_reset_after_table"] = el.reset_peak()
            record["rss_before_render_mb"] = el.now_mb()
            out = oi.render(nodes, segments, layers, preset, centre=centre, seed=seed)
            record["render_s"], record["render_cpu_s"] = clock.lap()
            record["render_peak_mb"] = el.peak_mb()
            record["segments_in_field"] = int(len(out["net"]["radius"]))
            z = 0.5 * (out["net"]["za"] + out["net"]["zb"])
            record["share_of_segments_below_volume"] = float((z > oi.INNER_BOTTOM_UM).mean())
            record["share_of_segments_above_volume"] = float((z < oi.TOP_UM).mean())
            pictures = {}
            for slab, entry in out["slabs"].items():
                pictures[slab] = entry["picture"]
                if "picture_no_removal" in entry:
                    pictures[slab + "_no_removal"] = entry["picture_no_removal"]
                record.setdefault("linear_finite", {})[slab] = bool(np.isfinite(entry["decorrelation"]).all())
            clock.lap()
            labels = {}
            for slab in out["slabs"]:
                labels[slab] = lb.make(out, layers, preset, slab, meta=meta, centre=centre, table=table)
            record["labels_s"], record["labels_cpu_s"] = clock.lap()
            record["labels_peak_mb"] = el.peak_mb()
            record["label_arrays"] = sum(1 for lab in labels.values() for v in lab.values() for a in (v.values() if isinstance(v, dict) else [v]) if isinstance(a, np.ndarray))
            record["label_megabytes"] = sum(a.nbytes for lab in labels.values() for v in lab.values() for a in (v.values() if isinstance(v, dict) else [v]) if isinstance(a, np.ndarray)) / 1e6
            record["labels"] = {slab: label_summary(lab) for slab, lab in labels.items()}
            record["export_px"] = preset.export_px
        else:
            oi, lb, rz = el.export_modules()
            if preset_name.endswith("4p5mm"):
                preset = oi.with_preset(oi.PRESETS[preset_name.replace("4p5mm", "6mm")], name=preset_name, field_mm=4.5)
            else:
                preset = oi.PRESETS[el.EXPORT_PRESET.get(preset_name, preset_name)]
            if how == "design" and el.NETWORKS[network][0] != "standin":
                layers = el.design_layers(network, meta)
                used = el.flat_depth_nodes(nodes, layers, device)
                record["layer_model"] = layers.source + ", node depths mapped onto the prototype's flat boundaries (91 and 200 um) by the device's slab rule"
            else:
                used = nodes
                record["layer_model"] = "prototype StandinLayers (flat 91 and 200 um) on the raw depths"
            record["layers_s"] = clock.lap()[0]
            record["rss_before_render_mb"] = el.now_mb()
            scene = oi.Scene(used, segments, meta, preset)
            record["scene_s"], record["scene_cpu_s"] = clock.lap()
            record["scene_peak_mb"] = el.peak_mb()
            shot = oi.render(scene, seed=seed)
            record["render_first_s"] = clock.lap()[0]
            shot = oi.render(scene, seed=seed)
            record["render_s"], record["render_cpu_s"] = clock.lap()
            record["render_peak_mb"] = el.peak_mb()
            record["segments_in_field"] = int(len(scene.segments))
            record["scene_layers"] = [(l["slab"], l["group"], l["bed"], round(l["depth"], 4), int(len(l["segments"]))) for l in scene.layers]
            slab_index = scene.layer_model.slab_of(scene.segments.depth)
            record["share_of_segments_below_slabs"] = float((slab_index == 2).mean())
            pictures = dict(shot.images)
            record["linear_finite"] = {slab: bool(np.isfinite(v).all()) for slab, v in shot.linear.items()}
            labels = lb.labels(scene, shot, fine=True)
            record["labels_s"], record["labels_cpu_s"] = clock.lap()
            record["labels_peak_mb"] = el.peak_mb()
            record["label_arrays"] = sum(1 for v in labels.values() if isinstance(v, np.ndarray))
            record["label_megabytes"] = sum(v.nbytes for v in labels.values() if isinstance(v, np.ndarray)) / 1e6
            record["labels"] = label_summary({k: v for k, v in labels.items() if not k.endswith("_fine")})
            record["export_px"] = preset.export_pixels
        record["pictures"] = {slab: el.picture_stats(p) for slab, p in pictures.items()}
        record["digest"] = {slab: el.digest(p) for slab, p in pictures.items()}
        for slab, p in pictures.items():
            Image.fromarray(p).save(out_dir / f"{tag}__{slab}.png")
        record["ok"] = True
    except Exception as error:  # the record says how it failed
        record["ok"] = False
        record["error"] = f"{type(error).__name__}: {error}"
        record["traceback"] = traceback.format_exc()[-1500:]
    record["peak_mb"] = el.peak_mb()
    record["load_end"] = el.load_average()
    with open(out_dir / "runs.jsonl", "a") as handle:
        handle.write(json.dumps(record, default=float) + "\n")
    print(json.dumps({k: v for k, v in record.items() if k not in ("labels", "pictures", "digest", "scene_layers", "traceback")}, default=float))
    if not record["ok"]:
        print(record["traceback"])


if __name__ == "__main__":
    main()
