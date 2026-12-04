"""Render the stand-in networks with a preset and take the matched measurements on the pictures.

Used by the fitting scripts and by measure_render.py. The measurements are those of analysis.py,
the grouping that of summarise.py, so that a rendered group prints beside a real one.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import analysis as an
import instrument as oi
import standin
import summarise

WORK = Path(__file__).resolve().parent.parent / "work"
_SCENES: dict = {}
_NETWORKS: dict = {}


def scene_for(eye: str, preset: oi.Preset) -> oi.Scene:
    """The scene of an eye for the geometry of a preset; coverage is drawn once per geometry."""
    if eye not in _NETWORKS:
        _NETWORKS[eye] = standin.load(eye)
    key = (eye, preset.field_mm, preset.pixels, preset.alpha0_per_ms, preset.axial_fwhm_um, preset.axial_profile)
    if key not in _SCENES:
        nodes, segments, meta = _NETWORKS[eye]
        _SCENES[key] = oi.Scene(nodes, segments, meta, preset)
    scene = _SCENES[key]
    old = scene.preset
    if (old.overlap_b, old.scan_duty) != (preset.overlap_b, preset.scan_duty):
        scene._signal_cache.clear()
    scene.preset = preset
    return scene


def records(
    preset: oi.Preset,
    eyes: tuple[str, ...] = ("eye2001_3mm", "eye2003_3mm"),
    seeds: tuple[int, ...] = (1, 2),
    slabs: tuple[str, ...] = ("superficial", "deep", "deep_raw", "all"),
    widths: bool = True,
    strengths: dict | None = None,
    sampler=None,
) -> dict:
    """Measurements of rendered pictures in the form of measure_real.py. sampler(seed) -> strengths."""
    images, pairs = [], []
    um = 1000.0 * preset.field_mm / preset.export_pixels
    for eye in eyes:
        scene = scene_for(eye, preset)
        for seed in seeds:
            st = sampler(seed) if sampler else strengths
            fovea = scene.meta.get("anat", {}).get("fovea", [0.0, 0.0])
            an.FOVEA = (
                (scene.grid.centre[1] + preset.field_mm / 2 - fovea[1]) * 1000.0 / um - 0.5,
                (fovea[0] - (scene.grid.centre[0] - preset.field_mm / 2)) * 1000.0 / um - 0.5,
            )
            shot = oi.render(scene, seed=seed, strengths=st, slabs=tuple(k for k in oi.SLABS if k in slabs or (k == 'deep' and 'deep_raw' in slabs) or k == 'superficial'))
            valid = an.icon_mask(shot.images["superficial"].shape, preset.device, False)
            for slab in slabs:
                img = shot.images[slab].astype(np.float32)
                record = {"device": preset.device, "field": preset.field_mm, "slab": slab, "dataset": "render", "key": f"{eye}/{seed}", "um": um, "pixels": img.shape[0]}
                record.update(an.everything(img, um, valid, widths=widths, seed=seed))
                record["hist"] = an.histogram(img, valid).tolist()
                zone = an.avascular_zone(img, um, valid)
                if zone["ok"]:
                    record["zone_hist"] = an.histogram(img, zone["inner"]).tolist()
                images.append(record)
            sup = shot.images["superficial"].astype(np.float32)
            for slab in slabs:
                if slab != "superficial":
                    result = an.replica(shot.images[slab].astype(np.float32), sup, um, valid)
                    result.update({"dataset": "render", "device": preset.device, "field": preset.field_mm, "key": f"{eye}/{seed}", "slab": slab})
                    pairs.append(result)
    an.FOVEA = None
    return {"images": images, "pairs": pairs}


def real_summary() -> dict:
    return json.loads((WORK / "real_summary.json").read_text())


def compare(rendered: dict, real: dict, slab_map: dict[str, str], labels: list[str], pair_map: dict[str, str] | None = None) -> None:
    """Print rendered beside real. slab_map: rendered slab -> key of a real group, e.g.
    {'superficial': 'angiovue/3.0/superficial/rose1'}."""
    summary = summarise.summarise(rendered)
    by_slab = {name.split("/")[2]: entry for name, entry in summary["images"].items()}
    header = f"{'':28s}" + "".join(f"{slab + ' render':>20s}{'real ' + key.split('/')[-1]:>30s}" for slab, key in slab_map.items())
    print(header)
    for label in labels:
        row = f"{label:28s}"
        for slab, key in slab_map.items():
            r, t = by_slab.get(slab, {}).get(label, {"n": 0}), real["images"].get(key, {}).get(label, {"n": 0})
            centre = "mean" if label in summarise.COUNTS else "median"
            row += f"{r[centre]:20.3f}" if r["n"] else f"{'-':>20s}"
            row += f"{t[centre]:12.3f} [{t['q25']:7.3f},{t['q75']:7.3f}]" if t["n"] else f"{'-':>30s}"
        print(row)
    if pair_map:
        pairs = {name.split("/")[2]: entry for name, entry in summary["pairs"].items()}
        for slab, key in pair_map.items():
            r, t = pairs.get(slab), real["pairs"].get(key)
            if r and t:
                for label in ("pearson", "contrast", "on_over_superficial_V", "on_vessels", "beside"):
                    if r[label]["n"] and t[label]["n"]:
                        print(f"pair {slab:9s} {label:22s} render {r[label]['median']:7.3f}   real {key}: {t[label]['median']:7.3f} [{t[label]['q25']:7.3f}, {t[label]['q75']:7.3f}]")


BASIC = [
    "grey.mean", "grey.p05", "grey.p25", "grey.p50", "grey.p75", "grey.p95", "grey.p99", "grey.share_0", "grey.share_255", "V",
    "zone.mean", "zone.sd", "zone.p99", "zone.share_0", "zone.skew", "zone.mean_over_V", "zone.sd_over_V",
    "zone.acf_x1", "zone.acf_x2", "zone.acf_y1", "zone.acf_y2", "zone.acf_d1",
    "vessel.cv", "vessel.acf_x1", "vessel.acf_y1", "vessel.share_255",
    "rows.jitter", "columns.jitter", "rows.dependence", "rows.bright", "rows.pairs_below_0.4", "rows.neighbour_corr",
    "surround.near_mean_over_V", "surround.far_mean_over_V", "surround.far_p10_over_V", "surround.far_p90_over_V", "surround.far_share_0",
    "width.all_p10", "width.all_p25", "width.all_median", "width.thin_median", "width.thin_steepest", "width.thin_peak_over_V",
    "width.thin_contrast_over_V", "width.wide_edge", "width.wide_peak_over_V",
    "peak.14-18", "peak.18-22", "peak.22-26", "peak.26-32", "peak.32-40", "peak.40-50", "peak.50-65", "peak.65-90", "peak.90-140",
]  # fmt: skip
