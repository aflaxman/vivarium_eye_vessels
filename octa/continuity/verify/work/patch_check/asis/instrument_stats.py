"""Statistics of an exported en face OCTA picture, for the renderer's fits and its tables.

The measuring judge's code (`design/judging_instrument/measure_code/measures.py`, tested in its
`test_measures.py`) does the measuring: `scan_statistics` is his `measure_run.measure_scan` with the working
arrays kept, so that three statistics can be added which his code does not have and which the floor of the
renderer is set on. They are applied to real pictures and to renders alike and are tested on synthetic
pictures in `test_render.py`:

hot pixels          inside the inner disc of the avascular zone (the judge's zone: radius 0.6 of the inscribed
                    one), a pixel is a single hot pixel if it reaches `level` V and none of its eight neighbours
                    reaches half its grey. Per 1000 pixels of the disc, for levels 0.10, 0.15 and 0.25 V; and
                    the share of the disc's pixels at or above each level (hot or not).
top of the scale    share of the pixels of the picture at grey 255, from 250, and between 238 and 241.
ring of the zone    mean, SD and share of black pixels in the ring between 0.6 and 0.9 of the inscribed radius
                    (still free of vessels; the slab is thicker there than in the core).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

OCTA = Path(__file__).resolve().parents[3]
MEASURE_CODE = OCTA / "design" / "judging_instrument" / "measure_code"
if str(MEASURE_CODE) not in sys.path:
    sys.path.insert(0, str(MEASURE_CODE))
import measures as ms  # noqa: E402
import realdata as rd  # noqa: E402

HOT_LEVELS = (0.10, 0.15, 0.25)
RING = np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], dtype=bool)


def hot_pixels(img: np.ndarray, region: np.ndarray, v: float, levels: tuple = HOT_LEVELS) -> dict:
    g = np.asarray(img, dtype=float)
    inner = ndi.binary_erosion(region, structure=np.ones((3, 3), dtype=bool), border_value=0)
    count = int(inner.sum())
    if count < 30 or not np.isfinite(v) or v <= 0:
        return {}
    neighbours = ndi.maximum_filter(g, footprint=RING, mode="nearest")
    out = {"hot_region_pixels": count}
    for level in levels:
        bright = inner & (g >= level * v)
        single = bright & (neighbours < 0.5 * g)
        out[f"zone_hot_per_1000_at_{level:g}"] = float(1000.0 * single.sum() / count)
        out[f"zone_bright_share_at_{level:g}"] = float(bright.sum() / count)
    return out


def zone_ring(img: np.ndarray, zone: dict, valid: np.ndarray, v: float) -> dict:
    if zone is None or not zone.get("ok"):
        return {}
    rr, cc = np.indices(img.shape)
    radius = np.hypot(rr - zone["row"], cc - zone["col"])
    r = zone["inscribed_radius_um"]  # in um; the judge keeps the centre in pixels
    um = zone.get("_um")
    ring = (radius > 0.6 * r / um) & (radius <= 0.9 * r / um) & valid
    g = np.asarray(img, dtype=float)[ring]
    if g.size < 30:
        return {}
    return {"ring_pixels": int(g.size), "ring_mean_rel": float(g.mean() / v), "ring_sd_rel": float(g.std() / v), "ring_black_share": float(np.mean(g <= 0))}


def top_of_scale(img: np.ndarray, valid: np.ndarray) -> dict:
    g = np.asarray(img)[valid]
    return {"share_at_255": float(np.mean(g >= 255)), "share_from_250": float(np.mean(g >= 250)), "share_238_to_241": float(np.mean((g >= 238) & (g <= 241))), "share_above_241": float(np.mean(g > 241))}


def _flat(result: dict) -> dict:
    out = {}
    for k, value in result.items():
        if k.startswith("_"):
            continue
        if isinstance(value, (np.floating, np.integer)):
            value = value.item()
        if isinstance(value, np.bool_):
            value = bool(value)
        out[k] = value
    return out


def scan_statistics(pictures: dict, um: float, device: str) -> dict:
    """pictures: slab -> array of grey levels. Returns slab -> flat measurements: everything of the
    judge's measure_scan (the superficial picture first; the deeper slabs take its plateau V and its zone
    and get the relations between slabs) and the additions of this module."""
    sup = np.asarray(pictures["superficial"], dtype=np.float32)
    valid = rd.valid_mask(device, sup.shape)
    first = ms.measure_picture(sup, um, valid)
    aux = first["_aux"]
    zone = dict(aux["zone"], _um=um) if aux["zone"] is not None else None
    out = {"superficial": _flat(first)}
    extra = {}
    if zone is not None and zone["ok"]:
        extra.update(hot_pixels(sup, zone["inner"], first["V"]))
        extra.update(zone_ring(sup, zone, valid, first["V"]))
    extra.update(top_of_scale(sup, valid))
    out["superficial"].update(extra)
    reference = {"V": first["V"], "zone": aux["zone"]}
    for slab, img in pictures.items():
        if slab == "superficial":
            continue
        img = np.asarray(img, dtype=np.float32)
        result = ms.measure_picture(img, um, valid, reference=reference)
        entry = _flat(result)
        entry.update({"pair_" + k: value for k, value in ms.slab_relation(sup, img, um, valid, aux["wide"], aux["zone"]).items()})
        if zone is not None and zone["ok"]:
            entry.update(hot_pixels(img, zone["inner"], first["V"]))
            entry.update(zone_ring(img, zone, valid, first["V"]))
        entry.update(top_of_scale(img, valid))
        out[slab] = entry
    return out


def quick_floor_statistics(pictures: dict, um: float, device: str) -> dict:
    """The part of scan_statistics that the floor is fitted on, without ridges, spectra and lines (four
    times faster): plateau, zone, grey levels, hot pixels, ring; for deeper slabs with the superficial V and zone."""
    sup = np.asarray(pictures["superficial"], dtype=np.float32)
    valid = rd.valid_mask(device, sup.shape)
    wide = ms.wide_vessels(sup, um, valid)
    v = wide["V"] if wide is not None else float(np.percentile(ndi.gaussian_filter(sup, 0.7)[valid], 99.5))
    mask = ms.vessel_mask(sup, valid, v)
    zone = ms.avascular_zone(mask, um, valid)
    out = {}
    for slab, img in pictures.items():
        img = np.asarray(img, dtype=np.float32)
        entry = {"V": v, "zone_ok": bool(zone["ok"]), "zone_area_mm2": zone["area_mm2"]}
        entry.update({"grey_" + k: value for k, value in ms.grey_levels(img, valid, v).items()})
        if zone["ok"]:
            entry.update(ms.zone_levels(img, zone["inner"], v))
            for k, value in ms.autocorrelation(img, zone["inner"]).items():
                entry[f"zone_acf_{k}"] = value
            entry.update(hot_pixels(img, zone["inner"], v))
            entry.update(zone_ring(img, dict(zone, _um=um), valid, v))
        entry.update(top_of_scale(img, valid))
        if slab != "superficial":
            entry.update({"pair_" + k: value for k, value in ms.slab_relation(sup, img, um, valid, wide, zone).items()})
        out[slab] = entry
    return out


def summary(values: list) -> dict:
    """Statistics of a set of pictures: never one entry per picture."""
    x = np.array([v for v in values if v is not None and np.isfinite(v)], dtype=float)
    if x.size == 0:
        return {"n": 0}
    return {"n": int(x.size), "median": float(np.median(x)), "q25": float(np.percentile(x, 25)), "q75": float(np.percentile(x, 75)), "p10": float(np.percentile(x, 10)), "p90": float(np.percentile(x, 90)), "min": float(x.min()), "max": float(x.max()), "mean": float(x.mean()), "sd": float(x.std()), "robust_sd": ms.robust_sd(x)}
