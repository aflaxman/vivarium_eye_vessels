"""One tile through the 'export' prototype (the copy in panel_work/export, unchanged). Run as python -I -B.

    python -I -B render_export.py DESIGN EYE DEVICE SLAB SEED OUT_PREFIX      DEVICE: triton | plex; SLAB: superficial | deep

Writes OUT_PREFIX.png (the device's own pixel grid, 8 bit) and OUT_PREFIX.json (what was done).
The acquisition is the prototype's nominal one: instrument.DEFAULT_STRENGTHS (strengths=None).

The prototype cuts slabs at two FLAT depths. The slab surfaces of the panel follow the layers of the
network's own design and are not flat, so the depth of every node is rewritten before the network is handed
over: piecewise linearly, so that the surface between the slabs comes to lie at 0.100 mm and the bottom of
the deep slab at 0.200 mm. Nothing but slab membership reads depth in this prototype (its fitted presets have
no axial term), so this hands it the panel's slab rule and changes nothing else.
"""
from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "export"))

import design_layers as dl  # noqa: E402
import instrument as oi  # noqa: E402

PRESET = {"triton": "triton_3mm", "plex": "plex_3mm"}
DEVICE_RULE = {"triton": "triton", "plex": "zeiss"}
FLAT_MIDDLE, FLAT_BOTTOM = 0.100, 0.200


def flattened_depth(depth: np.ndarray, middle: np.ndarray, bottom: np.ndarray) -> np.ndarray:
    upper = FLAT_MIDDLE * depth / np.maximum(middle, 1e-6)
    lower = FLAT_MIDDLE + (FLAT_BOTTOM - FLAT_MIDDLE) * (depth - middle) / np.maximum(bottom - middle, 1e-6)
    below = FLAT_BOTTOM + (depth - bottom)
    return np.where(depth < middle, upper, np.where(depth < bottom, lower, below))


def main() -> None:
    design, eye, device, slab, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
    started = time.time()
    preset = oi.PRESETS[PRESET[device]]
    assert preset.axial_fwhm_um == 0.0  # depth acts through slab membership only
    nodes, segments, meta = dl.load_network(design, eye)
    assert tuple(meta["field"]["centre"]) == (0.0, 0.0) and meta["field"]["side"] == 3.0 and preset.field_mm == 3.0
    layers = dl.DesignLayers(design, eye)
    x, y, depth = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    top, middle, bottom = layers.slab_surfaces(DEVICE_RULE[device], x, y)  # the same surfaces as RULES in render_physics.py
    in_field = (np.abs(x) <= 1.6) & (np.abs(y) <= 1.6)
    above_top = int((depth[in_field] < top[in_field]).sum())  # the prototype has no top surface: there must be nothing above it
    flat = nodes.assign(depth=flattened_depth(depth, middle, bottom))
    scene = oi.Scene(flat, segments, meta, preset, layers=oi.StandinLayers(superficial_bottom=FLAT_MIDDLE, intermediate_bottom=0.5 * (FLAT_MIDDLE + FLAT_BOTTOM), deep_bottom=FLAT_BOTTOM))
    scene_seconds = time.time() - started
    shot = oi.render(scene, seed=seed, strengths=None, slabs=(slab,))
    picture = shot.images[slab]
    assert picture.dtype == np.uint8 and picture.shape == (preset.export_pixels, preset.export_pixels)
    Image.fromarray(picture).save(out + ".png")
    m = preset.motion
    events = []
    for volume, (e, axis) in enumerate(shot.parts["volumes"]):
        lines = [float(v) for v in e["line"][e["line"] > 0]]
        raises = e["raise"][e["raise"] > 0]
        steps = np.flatnonzero((np.diff(e["dx"]) != 0) | (np.diff(e["dy"]) != 0))
        events.append({
            "volume": volume, "lines": lines, "strong_lines": int(sum(v >= m.line_strong[0] for v in lines)),
            "raises": int(len(raises)), "largest_raise": float(raises.max()) if len(raises) else 0.0,
            "band": bool((e["gain"] != 1).any()), "blink": bool(e["blink"].any()), "displacement_steps": int(len(steps)),
            "largest_displacement_um": float(np.hypot(e["dx"], e["dy"]).max() * 1000.0 * scene.grid.p),
        })
    layers_of_scene = [{"slab": layer["slab"], "group": layer["group"], "bed": layer["bed"], "segments": int(len(layer["segments"]))} for layer in scene.layers]
    record = {
        "prototype": "export", "design": design, "eye": eye, "device": device, "preset": preset.name, "slab": slab, "seed": seed, "pixels": int(picture.shape[0]),
        "strengths": shot.strengths, "slab_rule": dl.SLAB_RULE_TEXT[DEVICE_RULE[device]], "removal": preset.removal, "removal_residue": preset.removal_residue, "jpeg_quality_in_prototype": preset.display[slab].jpeg_quality,
        "nodes_above_top_surface_in_field": above_top, "scene_layers": layers_of_scene, "events": events,
        "blink": any(e["blink"] for e in events), "band": any(e["band"] for e in events), "strong_lines": int(sum(e["strong_lines"] for e in events)),
        "largest_line": max([v for e in events for v in e["lines"]], default=0.0), "largest_raise": max(e["largest_raise"] for e in events),
        "scene_seconds": round(scene_seconds, 1), "total_seconds": round(time.time() - started, 1),
        "peak_memory_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0),
        "mean": float(picture.mean()), "min": int(picture.min()), "max": int(picture.max()),
    }
    Path(out + ".json").write_text(json.dumps(record, indent=1))
    print(json.dumps({k: record[k] for k in ("design", "eye", "device", "slab", "seed", "nodes_above_top_surface_in_field", "blink", "band", "strong_lines", "largest_line", "largest_raise", "scene_seconds", "total_seconds", "peak_memory_mb", "mean", "min", "max")}))
    print("   layers:", [(l["slab"], l["group"], l["bed"], l["segments"]) for l in layers_of_scene])


if __name__ == "__main__":
    main()
