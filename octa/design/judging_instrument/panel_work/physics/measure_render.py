"""The matched measurements on renderings of the stand-in networks with one preset.

    measure_preset(preset, ...) -> {slab: summary like measure_real.measure_set, pairs: {...}}

A rendering knows the lumen under each ridge, so the widths are also given against the lumen.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import interchange as ix
import measure
import measure_real
import octa_instrument as oi

STANDIN = Path(__file__).resolve().parents[2] / "standin"


def standin_layers(meta: dict) -> oi.LayerModel:
    """Flat layers (the stand-in has vessels at fixed depths) with a pit inside the avascular
    zone, where the inner layers thin to nothing as they do in a fovea."""
    radius = min(r for _, r in meta["avascular_zone_outline_deg_mm"])
    return oi.LayerModel(pit_radii_mm=(0.75 * radius, 0.98 * radius))


def lumen_under(ridge: dict, net: dict, um: float, field_mm: float, centre: tuple[float, float]) -> float:
    """Diameter (um) of the widest vessel whose axis passes within 12 um of the ridge centre."""
    x = 1000.0 * centre[0] - 500.0 * field_mm + (ridge["x"] + 0.5) * um
    y = 1000.0 * centre[1] + 500.0 * field_mm - (ridge["y"] + 0.5) * um
    ax, ay = net["xb"] - net["xa"], net["yb"] - net["ya"]
    t = np.clip(((x - net["xa"]) * ax + (y - net["ya"]) * ay) / np.maximum(ax**2 + ay**2, 1e-9), 0.0, 1.0)
    distance = np.hypot(net["xa"] + t * ax - x, net["ya"] + t * ay - y)
    near = distance < np.maximum(12.0, net["radius"])
    return float(2.0 * net["radius"][near].max()) if near.any() else float("nan")


def measure_preset(
    preset: oi.Preset,
    eyes: tuple[str, ...] = ("eye2001_3mm", "eye2003_3mm"),
    seeds: tuple[int, ...] = (1, 2),
    strengths: oi.Strengths | None = None,
    slabs: tuple[str, ...] = ("superficial", "deep_complex", "all"),
    keep: bool = False,
    rules: dict | None = None,
) -> dict:
    """rules: None renders with the slab rules of the device (preset.slabs); pass
    oi.STANDIN_SLABS for the boundaries at 91 and 136 um that the task fixes for the stand-in."""
    rows = {slab: [] for slab in slabs}
    rows.update({slab + "_no_removal": [] for slab in slabs if slab not in ("superficial", "all", "retina")})
    thin = {key: [] for key in rows}
    relations = {key: [] for key in rows if key != "superficial"}
    widths = []
    pictures = {}
    seconds = []
    for eye in eyes:
        nodes, segments, meta = ix.load(STANDIN / eye)
        layers = standin_layers(meta)
        for seed in seeds:
            out = oi.render(nodes, segments, layers, preset, seed=seed, strengths=strengths, slabs=slabs, rules=rules, outer="retina" in slabs)
            seconds.append(out["seconds"])
            um = 1000.0 * preset.field_mm / preset.export_px
            images = {}
            for slab, entry in out["slabs"].items():
                images[slab] = entry["picture"].astype(float)
                if "picture_no_removal" in entry:
                    images[slab + "_no_removal"] = entry["picture_no_removal"].astype(float)
            for key, img in images.items():
                result = measure.measure_picture(img, um)
                flat = measure_real.flatten(result)
                flat["lines.rows.events"] = flat["lines.rows.bright"] + flat["lines.rows.dark"] + flat["lines.rows.breaks"]
                flat["lines.cols.events"] = flat["lines.cols.bright"] + flat["lines.cols.dark"] + flat["lines.cols.breaks"]
                rows[key].append(flat)
                profile = measure_real.thin_profile(result["_ridge_list"])
                if profile is not None:
                    thin[key].append(profile)
                if key == "superficial":
                    for ridge in result["_ridge_list"]:
                        if ridge.get("isolated", True):
                            lumen = lumen_under(ridge, out["net"], um, preset.field_mm, (0.0, 0.0))
                            widths.append((lumen, ridge["fwhm_um"], ridge["derivative_um"], ridge.get("peak_rel", np.nan)))
                if key != "superficial":
                    core = measure.avascular_core(images["superficial"], um)
                    relations[key].append(measure.slab_relation(images["superficial"], img, um, None, core))
            if keep:
                pictures[(eye, seed)] = {key: img.astype(np.uint8) for key, img in images.items()}
    out = {"sets": {key: {"summary": measure_real.summarise(value), "pictures": len(value)} for key, value in rows.items()}}
    for key, value in thin.items():
        if value:
            out["sets"][key]["thin_profile_median"] = np.median(np.array(value), axis=0).tolist()
    out["pairs"] = {key: {"summary": measure_real.summarise(value), "pairs": len(value)} for key, value in relations.items()}
    widths = np.array(widths)
    out["widths"] = widths
    out["seconds_per_render"] = float(np.mean(seconds))
    if keep:
        out["pictures"] = pictures
    return out


def width_table(widths: np.ndarray) -> dict:
    """Apparent width against the lumen under the ridge, by lumen class."""
    table = {}
    for name, lo, hi in (("capillaries 3.6-8 um", 3.0, 8.0), ("10-20 um", 10.0, 20.0), ("20-40 um", 20.0, 40.0), ("40 um and more", 40.0, 500.0)):
        pick = (widths[:, 0] >= lo) & (widths[:, 0] < hi)
        if pick.sum() >= 3:
            table[name] = {
                "n": int(pick.sum()),
                "lumen_median": float(np.median(widths[pick, 0])),
                "fwhm_median": float(np.median(widths[pick, 1])),
                "fwhm_minus_lumen_median": float(np.median(widths[pick, 1] - widths[pick, 0])),
                "derivative_minus_lumen_median": float(np.median(widths[pick, 2] - widths[pick, 0])),
                "peak_rel_median": float(np.nanmedian(widths[pick, 3])),
            }
    return table
