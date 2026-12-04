"""One tile through the 'physics' prototype (the copy in panel_work/physics, unchanged).

    python render_physics.py DESIGN EYE DEVICE SLAB SEED OUT_PREFIX      DEVICE: triton | plex; SLAB: superficial | deep

Writes OUT_PREFIX.png (the device's own pixel grid, 8 bit) and OUT_PREFIX.json (what was done).
The acquisition is the prototype's nominal one: Strengths() with every multiplier at 1 and no offsets.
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
sys.path.insert(0, str(HERE.parent / "physics"))

import design_layers as dl  # noqa: E402
import octa_instrument as oi  # noqa: E402

PRESET = {"triton": "triton_3mm", "plex": "plex_3mm"}
# The slab rule of the panel (design_layers.py). For the Triton it is the prototype's own TRITON_SLABS. For the PLEX
# the surface between the slabs is 0.6 x (RPE - 110 um), where the prototype's ZEISS_SLABS has 0.7 (see design_layers.py).
DEVICE_RULE = {"triton": "triton", "plex": "zeiss"}
RULES = {
    "triton": {"superficial": (("ILM", 2.6), ("IPL_INL", 15.6)), "deep_complex": (("IPL_INL", 15.6), ("IPL_INL", 70.2))},
    "plex": {"superficial": (("ILM", 0.0), ("PANEL_ZEISS_MIDDLE", 0.0)), "deep_complex": (("PANEL_ZEISS_MIDDLE", 0.0), ("ZEISS_OPL", 0.0))},
}
assert RULES["triton"]["superficial"] == oi.TRITON_SLABS["superficial"] and RULES["triton"]["deep_complex"] == oi.TRITON_SLABS["deep_complex"]


class PanelLayers:
    """The layer model of the capillary design in the form the prototype asks for: boundary(name, x_mm, y_mm) in um.

    From the design: ILM, NFL/GCL, GCL/IPL, IPL/INL, INL/OPL, OPL/ONL, RPE. The design files stop there; the four
    boundaries that only set the reflectance of the outer retina follow the prototype's own default spacings:
    Henle's fibres 25 um thick where the inner retina is full, thinning with it to 10 um; ELM 60 um, EZ 35 um
    above the RPE; Bruch's membrane 20 um below it."""

    uniform_reflectance = None

    def __init__(self, layers: dl.DesignLayers, field_mm: float):
        self.layers = layers
        gx, gy = np.meshgrid(np.linspace(-field_mm / 2, field_mm / 2, 121), np.linspace(-field_mm / 2, field_mm / 2, 121))
        self.full_inner_um = float(np.percentile(1000.0 * layers.surface("opl_onl", gx, gy), 90))
        self.depths_um = {"BM": float(1000.0 * layers.surface("rpe", gx, gy).max() + 20.0)}

    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        lay = self.layers
        if name == "ILM":
            return np.zeros(np.broadcast(x_mm, y_mm).shape)
        direct = {"NFL_GCL": "nfl_gcl", "GCL_IPL": "gcl_ipl", "IPL_INL": "ipl_inl", "INL_OPL": "inl_opl", "OPL_ONL": "opl_onl", "RPE": "rpe"}
        if name in direct:
            return 1000.0 * lay.surface(direct[name], x_mm, y_mm)
        rpe = 1000.0 * lay.surface("rpe", x_mm, y_mm)
        if name == "ZEISS_OPL":
            return rpe - 110.0
        if name == "PANEL_ZEISS_MIDDLE":
            return dl.ZEISS_FRACTION * (rpe - 110.0)
        if name == "ZEISS_IPL":
            return 0.7 * (rpe - 110.0)
        if name == "BM":
            return rpe + 20.0
        if name == "EZ":
            return rpe - 35.0
        if name == "ELM":
            return rpe - 60.0
        if name == "HFL_ONL":
            opl = 1000.0 * lay.surface("opl_onl", x_mm, y_mm)
            fibres = np.maximum(25.0 * np.clip(opl / self.full_inner_um, 0.0, 1.0), 10.0)
            return np.minimum(opl + fibres, rpe - 60.0)
        raise KeyError(name)


def main() -> None:
    design, eye, device, slab, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
    started = time.time()
    preset = oi.PRESETS[PRESET[device]]
    nodes, segments, meta = dl.load_network(design, eye)
    centre = tuple(meta["field"]["centre"])
    assert centre == (0.0, 0.0) and meta["field"]["side"] == 3.0 and preset.field_mm == 3.0
    layers = PanelLayers(dl.DesignLayers(design, eye), preset.field_mm)
    slab_name = {"superficial": "superficial", "deep": "deep_complex"}[slab]

    # The prototype's volume stops 205 um below the ILM. Here the deepest slab surface and the deepest lumen of the
    # network can lie deeper, so the volume is given the depth it needs (a module constant, set at run time).
    half = preset.field_mm / 2 + 0.1
    gx, gy = np.meshgrid(np.linspace(-half, half, 161), np.linspace(-half, half, 161))
    bottom_name, bottom_offset = RULES[device]["deep_complex"][1]
    deepest_surface = float((layers.boundary(bottom_name, gx, gy) + bottom_offset).max())
    near = (nodes["x"].abs() <= half) & (nodes["y"].abs() <= half)
    a_in = near.reindex(segments["a"]).to_numpy() | near.reindex(segments["b"]).to_numpy()
    lumen_bottom = 1000.0 * (np.maximum(nodes["depth"].reindex(segments["a"]).to_numpy(), nodes["depth"].reindex(segments["b"]).to_numpy()) + segments["radius"].to_numpy())[a_in]
    needed = max(deepest_surface, float(lumen_bottom.max())) + 5.0
    oi.INNER_BOTTOM_UM = max(205.0, 5.0 * float(np.ceil(needed / 5.0)))

    result = oi.render(nodes, segments, layers, preset, centre=centre, seed=seed, strengths=oi.Strengths(), slabs=(slab_name,), rules=RULES[device])
    picture = result["slabs"][slab_name]["picture"]
    assert picture.dtype == np.uint8 and picture.shape == (preset.export_px, preset.export_px)
    Image.fromarray(picture).save(out + ".png")
    events = [e for volume in result["events"] for e in volume]
    record = {
        "prototype": "physics", "design": design, "eye": eye, "device": device, "preset": preset.name, "slab": slab, "prototype_slab": slab_name,
        "seed": seed, "pixels": int(picture.shape[0]), "strengths": oi.Strengths().__dict__, "rules": {k: [list(v[0]), list(v[1])] for k, v in RULES[device].items()},
        "slab_rule": dl.SLAB_RULE_TEXT[DEVICE_RULE[device]], "removal": preset.removal, "removal_residual": preset.removal_residual, "volume_bottom_um": oi.INNER_BOTTOM_UM, "deepest_slab_surface_um": deepest_surface,
        "deepest_lumen_um": float(lumen_bottom.max()), "events": events, "blink": any(e["kind"] == "blink" for e in events),
        "largest_line_share": max([e["share"] for e in events if e["kind"] == "motion"], default=0.0),
        "segments_in_reach": int(len(result["net"]["radius"])), "render_seconds": round(result["seconds"], 1), "total_seconds": round(time.time() - started, 1),
        "peak_memory_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0),
        "mean": float(picture.mean()), "min": int(picture.min()), "max": int(picture.max()),
    }
    Path(out + ".json").write_text(json.dumps(record, indent=1))
    print(json.dumps({k: record[k] for k in ("design", "eye", "device", "slab", "seed", "volume_bottom_um", "blink", "largest_line_share", "segments_in_reach", "render_seconds", "total_seconds", "peak_memory_mb", "mean", "min", "max")}))


if __name__ == "__main__":
    main()
