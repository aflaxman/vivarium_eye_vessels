"""Bench phantoms of my own for both prototypes: straight channels of known lumen.

    python [-I -B] bench.py physics|export OUT.json [mo su yao gao flow lumen grid]

mo     Mo 2016 (AngioVue 3 mm, superficial and deep superimposed, against adaptive-optics
       fluorescein angiography): width between the extrema of the derivative of the mean profile of
       pieces about 100 um long, minus the lumen: +5.7 um (SD 3.2), no relation to the lumen from
       3.6 to 38.7 um; smallest drawn width 11 um.
su     Su 2016 (AngioVue on a chip): channels 8, 12, 24, 32, 64 um wide and 17 um deep, mean of the
       pixels above half maximum of the maximum projection: 0.278, 0.303, 0.338, 0.342, 0.362;
       plateau of the fitted law 0.37, 0.33, 0.31 and B 0.32, 0.47, 0.63 at sampling steps of 11.5,
       17.4 and 23.0 um.
yao    Yao 2021 (PLEX Elite, against adaptive optics): bilinear upsampling to 0.8 um, Otsu, width
       minus lumen +4.7 um at 10 um sampling and +4.2 um at 18 um; lumens below 45 um +4.7 and
       +6.1, 45 um and above +4.6 and +2.7.
gao    Gao 2016 (AngioVue): background of the avascular zone against signal strength S:
       mean 5.60e-5 S - 0.0391, SD 5.58e-6 S + 0.00215 (decorrelation; a wide vessel is about 0.36).
flow   capillaries of one lumen at several speeds, each preset: brightness against the same lumen
       without a speed.
lumen  brightness on the centre line against lumen, each preset, each bed depth.
grid   Mo's widening and the brightness of capillaries for a grid of overlap constants B and beams.

The phantoms are networks in the exchange format (round lumens), except Su's channels in the
thin-volume prototype, which has rectangular channels of its own (its `phantom` argument). Reading
of the pictures is the same for both prototypes: mean profiles across a vessel by bilinear
interpolation, as in measures.py.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import measures as ms
import render_lib as rl

PROTO = sys.argv[1] if len(sys.argv) > 1 else "export"
CLEAN = "clean" if PROTO == "physics" else {"speckle": 0.0, "background": 0.0, "motion": 0.0, "row_gain": 0.0, "tails": 0.0, "shadow": 0.0, "processing": 0.0}
NOISY = {"motion": 0.0, "blink": 0.0} if PROTO == "physics" else {"motion": 0.0}
MO_LUMENS = [3.6, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 14.2, 17.0, 20.0, 25.0, 30.0, 38.7]
PIXELS = {"angiovue_3mm": 304, "angiovue_6mm_hd": 400, "triton_3mm": 320, "triton_6mm": 320, "plex_3mm": 300, "plex_6mm": 500}
FIELD = {"angiovue_3mm": 3.0, "angiovue_6mm_hd": 6.0, "triton_3mm": 3.0, "triton_6mm": 6.0, "plex_3mm": 3.0, "plex_6mm": 6.0}


def geometry_changes(field_mm: float, pixels: int) -> dict:
    if PROTO == "physics":
        return {"field_mm": field_mm, "a_scans": pixels, "b_scans": pixels, "export_px": pixels}
    return {"field_mm": field_mm, "pixels": pixels, "export_pixels": pixels}


def smooth_off() -> dict:
    return {"export_smooth_px": 0.0} if PROTO == "physics" else {"smooth_px": 0.0}


def parallel_vessels(lumens_um, field_mm: float, angle_deg: float, depth_um: float = 62.0, speeds=None, spacing_um: float | None = None, capillary_below_um: float = 10.5):
    """Long straight round vessels side by side through the field, turned by angle_deg from the
    y axis. Returns nodes, segments, meta and for each vessel a point on it, with the unit tangent
    and normal (x, y; mm)."""
    count = len(lumens_um)
    spacing = (field_mm * 1000.0 * 0.86 / count if spacing_um is None else spacing_um) / 1000.0
    angle = np.deg2rad(angle_deg)
    tangent = np.array([np.sin(angle), np.cos(angle)])
    normal = np.array([np.cos(angle), -np.sin(angle)])
    offsets = (np.arange(count) - (count - 1) / 2) * spacing
    rows, segs = [], []
    for i, (lumen, offset) in enumerate(zip(lumens_um, offsets)):
        a = offset * normal - tangent * field_mm
        b = offset * normal + tangent * field_mm
        rows += [(a[0], a[1], depth_um / 1000.0), (b[0], b[1], depth_um / 1000.0)]
        speed = np.nan if speeds is None else speeds[i]
        segs.append((2 * i, 2 * i + 1, lumen / 2000.0, 3 if lumen < capillary_below_um else 1, 1, np.nan, speed))
    nodes = pd.DataFrame(rows, columns=["x", "y", "depth"])
    segments = pd.DataFrame(segs, columns=["a", "b", "radius", "kind", "bed", "flow", "speed"])
    meta = {"field": {"centre": [0.0, 0.0], "side": field_mm, "margin": 0.4}, "anat": {"fovea": [100.0, 100.0]}, "avascular_zone_outline_deg_mm": []}
    return nodes, segments, meta, [(offset * normal, tangent, normal) for offset in offsets]


def profiles_across(img: np.ndarray, field_mm: float, point, tangent, normal, reach_um: float, span_mm: float, step_um: float = 0.5) -> tuple[np.ndarray, np.ndarray, float]:
    """Grey along lines across a vessel: (positions along it, offsets across) by bilinear
    interpolation. Returns profiles, offsets (um) and the spacing along (um)."""
    um = 1000.0 * field_mm / img.shape[0]
    across = np.arange(-reach_um, reach_um + 1e-6, step_um)
    along = np.arange(-span_mm / 2, span_mm / 2, um / 1000.0)
    x = point[0] + along[:, None] * tangent[0] + across[None, :] / 1000.0 * normal[0]
    y = point[1] + along[:, None] * tangent[1] + across[None, :] / 1000.0 * normal[1]
    cols = (x + field_mm / 2) * 1000.0 / um - 0.5
    rows = (field_mm / 2 - y) * 1000.0 / um - 0.5
    return ndi.map_coordinates(img.astype(float), [rows, cols], order=1, mode="nearest"), across, um


def read_profile(profile: np.ndarray, across: np.ndarray, lumen_um: float, um: float) -> dict:
    """Peak, base, width at half height, width between the steepest points (Mo's rule) and the
    value that the ridge measure of measures.py reads (mean within half a pixel of the centre)."""
    step = across[1] - across[0]
    smooth = ndi.gaussian_filter1d(profile, 1.0 / step)
    centre = len(across) // 2
    window = np.abs(across) <= lumen_um / 2 + 10.0
    peak_index = int(np.nonzero(window)[0][np.argmax(smooth[window])])
    peak = float(smooth[peak_index])
    half_guess = 0.5 * lumen_um + 12.0
    outer = np.abs(across) >= half_guess + 35.0
    base = float(np.median(profile[outer])) if outer.sum() > 5 else float(np.min(profile))
    level = 0.5 * (peak + base)
    left = right = float("nan")
    for i in range(peak_index, 0, -1):
        if smooth[i - 1] < level <= smooth[i]:
            left = across[i] - step * (smooth[i] - level) / max(smooth[i] - smooth[i - 1], 1e-12)
            break
    for i in range(peak_index, len(across) - 1):
        if smooth[i + 1] < level <= smooth[i]:
            right = across[i] + step * (smooth[i] - level) / max(smooth[i] - smooth[i + 1], 1e-12)
            break
    slope = np.gradient(smooth, across)
    limit = np.abs(across - across[peak_index]) <= lumen_um / 2 + 30.0
    lo = np.nonzero(limit & (across <= across[peak_index]))[0]
    hi = np.nonzero(limit & (across >= across[peak_index]))[0]
    rise, fall = across[lo[np.argmax(slope[lo])]], across[hi[np.argmin(slope[hi])]]
    near = np.abs(across - across[peak_index]) <= 0.5 * um
    return {"peak": peak, "base": base, "fwhm_um": float(right - left), "derivative_um": float(fall - rise), "ridge_reading": float(profile[near].mean()), "centre_um": float(across[peak_index])}


def shot(nodes, segments, meta, preset: str, seed: int = 0, strengths=None, changes: dict | None = None, layer_model: str = "flat", phantom=None, slabs=None) -> dict:
    if PROTO == "physics":
        return rl.render_physics(nodes, segments, meta, preset, seed, strengths, changes, ("superficial", "all") if slabs is None else slabs, layer_model, phantom)
    return rl.render_export(nodes, segments, meta, preset, seed, strengths, changes)


def vessel_tables(lumens, preset: str, angles=(10.0, 35.0), strengths=None, changes: dict | None = None, depth_um: float = 62.0, slab: str = "all", seeds=(0,), piece_um: float | None = None, speeds=None, field_mm: float | None = None, readings=("picture",)) -> dict:
    """Readings of straight vessels of the given lumens in one preset, from one set of renderings:
    for each reading one row per lumen, mean over angles (and over seeds and pieces when piece_um
    is given; then also SD, smallest and count). Readings: "picture" (the exported 8-bit picture,
    profiles by bilinear interpolation), "linear" (before the display curve), "enlarged" (the
    exported picture after a bicubic enlargement by 8, as Mo 2016 read it)."""
    field = FIELD[preset] if field_mm is None else field_mm
    groups = [list(range(i, min(i + 13, len(lumens)))) for i in range(0, len(lumens), 13)]
    collected = {reading: {i: [] for i in range(len(lumens))} for reading in readings}
    plateau = {reading: [] for reading in readings}
    for angle in angles:
        for group in groups:
            chosen = [lumens[i] for i in group] + [64.0]
            chosen_speeds = None if speeds is None else [speeds[i] for i in group] + [np.nan]
            nodes, segments, meta, places = parallel_vessels(chosen, field, angle, depth_um, chosen_speeds)
            for seed in seeds:
                res = shot(nodes, segments, meta, preset, seed, strengths, changes)
                for reading in readings:
                    img = np.asarray(res["linear"][slab] if reading == "linear" else res["pictures"][slab], dtype=float)
                    if reading == "enlarged":
                        img = ms.upsample_bicubic(img).astype(float)
                    wide_profiles, across, um = profiles_across(img, field, *places[-1], 120.0, 0.5 * field)
                    plateau[reading].append(read_profile(wide_profiles.mean(axis=0), across, 64.0, um)["peak"])
                    for local, i in enumerate(group):
                        profiles, across, um = profiles_across(img, field, *places[local], 0.5 * lumens[i] + 70.0, 0.5 * field)
                        if piece_um is None:
                            collected[reading][i].append(read_profile(profiles.mean(axis=0), across, lumens[i], um))
                        else:
                            per = max(2, int(round(piece_um / um)))
                            for k in range(0, len(profiles) - per + 1, per):
                                collected[reading][i].append(read_profile(profiles[k : k + per].mean(axis=0), across, lumens[i], um))
    out = {}
    for reading in readings:
        v = float(np.mean(plateau[reading]))
        rows = []
        for i, lumen in enumerate(lumens):
            got = collected[reading][i]
            row = {"lumen_um": lumen, "plateau": v, "pieces": len(got)}
            for key in ("peak", "base", "fwhm_um", "derivative_um", "ridge_reading"):
                values = np.array([r[key] for r in got], dtype=float)
                row[key] = float(np.nanmean(values))
                if piece_um is not None:
                    row[key + "_sd"] = float(np.nanstd(values))
                    row[key + "_min"] = float(np.nanmin(values))
            row["peak_over_plateau"] = (row["peak"] - row["base"]) / (v - row["base"]) if v > row["base"] else float("nan")
            row["reading_over_plateau"] = row["ridge_reading"] / v
            row["widening_derivative_um"] = row["derivative_um"] - lumen
            row["widening_fwhm_um"] = row["fwhm_um"] - lumen
            if speeds is not None:
                row["speed_mm_s"] = speeds[i]
            rows.append(row)
        out[reading] = rows
    return out


def vessel_table(lumens, preset: str, picture: bool = True, enlarged: bool = False, **kw) -> list[dict]:
    reading = "enlarged" if enlarged else "picture" if picture else "linear"
    return vessel_tables(lumens, preset, readings=(reading,), **kw)[reading]


def summary_mo(rows: list[dict]) -> dict:
    lumen = np.array([r["lumen_um"] for r in rows])
    widening = np.array([r["widening_derivative_um"] for r in rows])
    slope = float(np.polyfit(lumen, widening, 1)[0])
    return {
        "widening_mean_um": float(widening.mean()), "widening_sd_over_lumens_um": float(widening.std()), "widening_slope_um_per_um": slope,
        "widening_at_3p6_um": float(widening[0]), "widening_at_38p7_um": float(widening[-1]),
        "smallest_width_um": float(min(r["derivative_um"] for r in rows)),
        "widening_from_14um_mean_um": float(widening[lumen >= 14.0].mean()), "widening_below_10um_mean_um": float(widening[lumen < 10.0].mean()),
    }  # fmt: skip


def test_mo() -> dict:
    out = {"published": {"widening_mean_um": 5.7, "widening_sd_um": 3.2, "smallest_width_um": 11.0, "lumens_um": [3.6, 38.7], "relation_to_lumen": "none", "reading": "export enlarged to about 1.3 um per pixel; peak and trough of the derivative of the mean cross-section of pieces about 100 um long"}}
    clean = vessel_tables(MO_LUMENS, "angiovue_3mm", strengths=CLEAN, readings=("picture", "linear", "enlarged"))
    out["clean_picture"] = {"rows": clean["picture"], **summary_mo(clean["picture"])}
    out["clean_linear"] = {"rows": clean["linear"], **summary_mo(clean["linear"])}
    out["clean_picture_enlarged_as_mo_read_it"] = {"rows": clean["enlarged"], **summary_mo(clean["enlarged"])}
    no_smooth = vessel_tables(MO_LUMENS, "angiovue_3mm", strengths=CLEAN, changes=smooth_off(), readings=("picture", "enlarged"))
    out["clean_picture_without_the_smoothing_of_the_export"] = {"rows": no_smooth["picture"], **summary_mo(no_smooth["picture"])}
    out["clean_picture_without_the_smoothing_enlarged_as_mo_read_it"] = {"rows": no_smooth["enlarged"], **summary_mo(no_smooth["enlarged"])}
    noisy = vessel_tables(MO_LUMENS, "angiovue_3mm", strengths=NOISY, seeds=(1, 2, 3), piece_um=100.0, readings=("picture", "enlarged"))
    for name, key in (("noisy_pieces_of_100um", "picture"), ("noisy_pieces_of_100um_enlarged_as_mo_read_it", "enlarged")):
        rows = noisy[key]
        out[name] = {
            "rows": rows, **summary_mo(rows),
            "sd_within_a_lumen_um": float(np.mean([r["derivative_um_sd"] for r in rows])),
            "smallest_piece_width_um": float(min(r["derivative_um_min"] for r in rows)),
        }  # fmt: skip
    return out


def channel_value(img: np.ndarray, field_mm: float, place, width_um: float) -> float:
    """Su's reading: mean of the pixels of a channel that are above half of its maximum."""
    um = 1000.0 * field_mm / img.shape[0]
    n = img.shape[0]
    rr, cc = np.indices(img.shape)
    x = (cc + 0.5) * um / 1000.0 - field_mm / 2
    y = field_mm / 2 - (rr + 0.5) * um / 1000.0
    point, tangent, normal = place
    across = ((x - point[0]) * normal[0] + (y - point[1]) * normal[1]) * 1000.0
    along = (x - point[0]) * tangent[0] + (y - point[1]) * tangent[1]
    band = (np.abs(across) <= width_um / 2 + 40.0) & (np.abs(along) <= 0.3 * field_mm)
    values = img[band]
    return float(values[values > 0.5 * values.max()].mean())


def test_su() -> dict:
    widths = [8.0, 12.0, 24.0, 32.0, 64.0]
    published = {8: 0.278, 12: 0.303, 24: 0.338, 32: 0.342, 64: 0.362}
    out = {"published_relative_to_64um": {str(k): v / 0.362 for k, v in published.items()}, "published_plateau_by_step": {"11.5": 1.0, "17.4": 0.33 / 0.37, "23.0": 0.31 / 0.37}, "published_b_by_step": {"11.5": 0.32, "17.4": 0.47, "23.0": 0.63}}
    scans = 96
    # second variant: export prototype without its blur of the living eye (a chip has none); thin-volume prototype with
    # the beam at rest during an A-scan (its smoothing acts only at export, after the values read here)
    second = ("without the smoothing of the export", smooth_off()) if PROTO == "export" else ("beam at rest during an A-scan (scan duty 0)", {"scan_duty": 0.0})
    for label, extra in (("nominal preset", {}), second):
        by_step = {}
        for step in (11.5, 17.4, 23.0):
            field = scans * step / 1000.0
            changes = {**geometry_changes(field, scans), "volumes": 1, **extra}
            values = {}
            if PROTO == "physics":
                # its own phantom: rectangular channels 17 um deep in one material, several positions against the grid
                empty_nodes = pd.DataFrame({"x": [9.0, 9.1], "y": [9.0, 9.1], "depth": [0.05, 0.05]})
                empty_segments = pd.DataFrame({"a": [0], "b": [1], "radius": [0.003], "kind": [3], "bed": [1], "flow": [np.nan], "speed": [np.nan]})
                meta = {"field": {"centre": [0.0, 0.0], "side": field}, "avascular_zone_outline_deg_mm": []}
                for width in widths:
                    collected = []
                    for shift in np.linspace(0.0, step, 7)[:-1]:
                        res = shot(empty_nodes, empty_segments, meta, "angiovue_3mm", 0, CLEAN, changes, layer_model="uniform", phantom=[{"x_um": float(shift), "width_um": width, "top_um": 40.0, "bottom_um": 57.0}], slabs=("all",))
                        picture = np.asarray(res["linear"]["all"], dtype=float)
                        collected.append(picture[picture > 0.5 * picture.max()])
                    values[width] = float(np.concatenate(collected).mean())
            else:
                for width in widths:  # one channel per field: a round lumen of that diameter (no depth in this prototype)
                    collected = []
                    for angle in (4.0, 9.0):
                        nodes, segments, meta, places = parallel_vessels([width], field, angle, 48.0)
                        res = shot(nodes, segments, meta, "angiovue_3mm", 0, CLEAN, changes)
                        collected.append(channel_value(np.asarray(res["linear"]["all"], dtype=float), field, places[0], width))
                    values[width] = float(np.mean(collected))
            by_step[str(step)] = values
        out[label] = {
            "relative_to_64um_at_11.5": {str(int(w)): by_step["11.5"][w] / by_step["11.5"][64.0] for w in widths},
            "plateau_64um_by_step_relative": {s: by_step[s][64.0] / by_step["11.5"][64.0] for s in by_step},
            "relative_to_64um_by_step": {s: {str(int(w)): by_step[s][w] / by_step[s][64.0] for w in widths} for s in by_step},
            "values": {s: {str(int(w)): v for w, v in by_step[s].items()} for s in by_step},
        }
    return out


def otsu_widths(img: np.ndarray, field_mm: float, places, lumens) -> tuple[list[float], float]:
    """Yao's reading: bilinear upsampling to 0.8 um, global Otsu threshold, width = area of the
    binary vessel in a band round it over the length of the band."""
    um = 1000.0 * field_mm / img.shape[0]
    big = ndi.zoom(img.astype(float), um / 0.8, order=1, grid_mode=True, mode="nearest")
    level = float(threshold_otsu(big))
    binary = big > level
    n = big.shape[0]
    scale = field_mm * 1000.0 / n
    rr, cc = np.indices(big.shape, dtype=np.float32)
    x = (cc + 0.5) * scale / 1000.0 - field_mm / 2
    y = field_mm / 2 - (rr + 0.5) * scale / 1000.0
    widths = []
    for (point, tangent, normal), lumen in zip(places, lumens):
        across = ((x - point[0]) * normal[0] + (y - point[1]) * normal[1]) * 1000.0
        along = (x - point[0]) * tangent[0] + (y - point[1]) * tangent[1]
        band = (np.abs(across) < lumen / 2 + 60.0) & (np.abs(along) < 0.3 * field_mm)
        widths.append(float(binary[band].sum() * scale * scale / (0.6 * field_mm * 1000.0)))
    return widths, level


def test_yao() -> dict:
    lumens = [30.0, 37.7, 45.0, 60.8, 75.0]
    out = {"published": {"10um": {"all": 4.7, "below_45": 4.7, "from_45": 4.6}, "18um": {"all": 4.2, "below_45": 6.1, "from_45": 2.7}}}
    for label, field, pixels in (("10um_sampling_3mm", 3.0, 300), ("18um_sampling_9mm", 9.0, 500)):
        changes = geometry_changes(field, pixels) if field != 3.0 else None
        rows = []
        for seed, strengths, name in ((0, CLEAN, "clean"), (1, NOISY, "noisy")):
            per = {lumen: [] for lumen in lumens}
            half = {lumen: [] for lumen in lumens}
            levels = []
            for angle in ((10.0,) if PROTO == "physics" and field > 4.0 else (10.0, 35.0)):
                nodes, segments, meta, places = parallel_vessels(lumens, field, angle, 62.0, spacing_um=420.0 if field == 3.0 else 900.0)
                res = shot(nodes, segments, meta, "plex_3mm", seed, strengths, changes)
                img = np.asarray(res["pictures"]["superficial"], dtype=float)
                widths, level = otsu_widths(img, field, places, lumens)
                levels.append(level)
                for lumen, width, place in zip(lumens, widths, places):
                    per[lumen].append(width - lumen)
                    profiles, across, um = profiles_across(img, field, *place, 0.5 * lumen + 70.0, 0.5 * field)
                    half[lumen].append(read_profile(profiles.mean(axis=0), across, lumen, um)["fwhm_um"] - lumen)
            rows.append({
                "picture": name, "otsu_level_grey": float(np.mean(levels)),
                "otsu_widening_um": {str(lumen): float(np.mean(per[lumen])) for lumen in lumens},
                "half_height_widening_um": {str(lumen): float(np.mean(half[lumen])) for lumen in lumens},
                "otsu_widening_all_um": float(np.mean([np.mean(v) for v in per.values()])),
                "otsu_widening_below_45_um": float(np.mean([np.mean(per[d]) for d in lumens if d < 45.0])),
                "otsu_widening_from_45_um": float(np.mean([np.mean(per[d]) for d in lumens if d >= 45.0])),
            })  # fmt: skip
        out[label] = rows
    return out


def test_gao() -> dict:
    """A field without vessels at several signal strengths: level and spread of the linear
    background inside the zone (the pit) and outside it, relative to S = 1067."""
    strengths_s = [767.0, 917.0, 992.0, 1067.0, 1142.0, 1217.0]
    published_mean = {s: 5.60e-5 * s - 0.0391 for s in strengths_s}
    published_sd = {s: 5.58e-6 * s + 0.00215 for s in strengths_s}
    out = {
        "published_mean_relative": {str(int(s)): published_mean[s] / published_mean[1067.0] for s in strengths_s},
        "published_sd_over_mean": {str(int(s)): published_sd[s] / published_mean[s] for s in strengths_s},
        "published_mean_over_plateau_at_1067": published_mean[1067.0] / 0.362,
    }
    nodes = pd.DataFrame({"x": [90.0, 90.1], "y": [90.0, 90.1], "depth": [0.05, 0.05]})
    segments = pd.DataFrame({"a": [0], "b": [1], "radius": [0.003], "kind": [3], "bed": [1], "flow": [np.nan], "speed": [np.nan]})
    meta = {"field": {"centre": [0.0, 0.0], "side": 3.0, "margin": 0.4}, "anat": {"fovea": [0.0, 0.0]}, "avascular_zone_outline_deg_mm": [[float(a), 0.26] for a in range(0, 360, 2)]}
    slabs = ("all", "retina") if PROTO == "physics" else ("all",)
    for slab in slabs:
        rows = {}
        for s in strengths_s:
            values_in, values_out = [], []
            for seed in (1, 2, 3):
                if PROTO == "physics":
                    res = shot(nodes, segments, meta, "angiovue_3mm", seed, {"signal_offset": s - 1067.0, "motion": 0.0, "blink": 0.0}, None, layer_model="pit", slabs=(slab,))
                else:
                    res = shot(nodes, segments, meta, "angiovue_3mm", seed, {"signal": (s - 1067.0) / 800.0, "motion": 0.0}, None)
                img = np.asarray(res["linear"][slab], dtype=float)
                n = img.shape[0]
                rr, cc = np.indices(img.shape)
                radius = np.hypot(rr - (n - 1) / 2, cc - (n - 1) / 2) * 3.0 / n
                values_in.append(img[radius < 0.14])
                values_out.append(img[(radius > 0.6) & (radius < 1.3)])
            a, b = np.concatenate(values_in), np.concatenate(values_out)
            rows[str(int(s))] = {"zone_mean": float(a.mean()), "zone_sd": float(a.std()), "outside_mean": float(b.mean()), "outside_sd": float(b.std())}
        ref = rows["1067"]
        out[slab] = {
            "values": rows,
            "zone_mean_relative": {k: (v["zone_mean"] / ref["zone_mean"] if ref["zone_mean"] > 0 else float("nan")) for k, v in rows.items()},
            "zone_sd_over_mean": {k: (v["zone_sd"] / v["zone_mean"] if v["zone_mean"] > 0 else float("nan")) for k, v in rows.items()},
            "outside_mean_relative": {k: (v["outside_mean"] / ref["outside_mean"] if ref["outside_mean"] > 0 else float("nan")) for k, v in rows.items()},
            "outside_sd_over_mean": {k: (v["outside_sd"] / v["outside_mean"] if v["outside_mean"] > 0 else float("nan")) for k, v in rows.items()},
        }
    return out


def test_flow() -> dict:
    speeds = [float("nan"), 0.0, 0.01, 0.03, 0.1, 0.2, 0.3, 0.6, 1.0, 3.0]
    out = {"speeds_mm_s": ["none"] + speeds[1:]}
    variants = [("nominal", None)]
    if PROTO == "export":
        variants.append(("with its alternative flow response switched on (alpha0 2 per ms at 1.3 mm/s)", {"alpha0_per_ms": 2.0}))
    for label, changes in variants:
        table = {}
        for preset in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
            for lumen in (6.0, 30.0):
                rows = vessel_table([lumen] * len(speeds), preset, angles=(10.0, 35.0), strengths=CLEAN, changes=changes, picture=False, speeds=speeds, slab="superficial")
                reference = rows[0]["peak"] - rows[0]["base"]
                table[f"{preset}_lumen_{lumen:g}um"] = {
                    "brightness_relative_to_no_speed": [((r["peak"] - r["base"]) / reference if reference > 0 else float("nan")) for r in rows],
                    "peak_over_plateau": [r["peak_over_plateau"] for r in rows],
                }
        out[label] = table
    return out


def test_lumen() -> dict:
    lumens = [4.0, 5.0, 5.6, 6.0, 6.5, 7.0, 8.0, 9.0, 10.0, 12.0, 15.0, 20.0, 30.0]
    out = {"lumens_um": lumens}
    for preset in PIXELS:
        entry = {}
        for depth, bed in ((62.0, "superficial bed, 62 um"), (115.0, "intermediate bed, 115 um"), (157.0, "deep bed, 157 um")):
            if depth != 62.0 and (PROTO == "export" or FIELD[preset] > 4.0):
                continue  # the export prototype has no depth within a slab; at 6 mm one depth suffices
            angles = (10.0,) if PROTO == "physics" and FIELD[preset] > 4.0 else (10.0, 35.0)  # a 6 mm field of the thin volume takes two minutes
            got = vessel_tables(lumens, preset, angles=angles, strengths=CLEAN, depth_um=depth, slab="all", readings=("picture", "linear"))
            pic, lin = got["picture"], got["linear"]
            entry[bed] = {
                "picture_peak_over_plateau": [r["peak_over_plateau"] for r in pic],
                "picture_ridge_reading_over_plateau": [r["reading_over_plateau"] for r in pic],
                "picture_fwhm_um": [r["fwhm_um"] for r in pic],
                "picture_derivative_um": [r["derivative_um"] for r in pic],
                "linear_peak_over_plateau": [r["peak_over_plateau"] for r in lin],
                "linear_fwhm_um": [r["fwhm_um"] for r in lin],
                "picture_plateau_grey": pic[0]["plateau"],
            }
        out[preset] = entry
    return out


def test_grid() -> dict:
    """Mo's numbers and the brightness of capillaries of 5 to 8 um for a grid of B and beam."""
    rows = []
    lumens = [3.6, 5.0, 6.0, 7.0, 8.0, 10.0, 14.2, 20.0, 30.0, 38.7]
    keys = ("widening_mean_um", "widening_slope_um_per_um", "widening_at_3p6_um", "widening_at_38p7_um", "smallest_width_um")
    if PROTO == "export":
        combos = [(beam, b, None) for beam in (8.6, 11.8, 15.0, 20.0) for b in (0.15, 0.26, 0.32, 0.47, 0.63)]
    else:  # the thin volume also has an axial gate (18 um in its AngioVue preset): beam, B, gate
        combos = [(8.6, 0.26, 18.0), (8.6, 0.15, 18.0), (8.6, 0.47, 18.0), (15.0, 0.26, 18.0), (8.6, 0.26, 10.0), (8.6, 0.47, 10.0), (8.6, 0.26, 5.0), (8.6, 0.47, 5.0), (8.6, 0.75, 5.0)]
    for beam, b, gate in combos:
        changes = {"beam_fwhm_um": beam, "overlap_b": b}
        if gate is not None:
            changes["axial_fwhm_um"] = gate
        got = vessel_tables(lumens, "angiovue_3mm", strengths=CLEAN, changes=changes, angles=(10.0, 35.0), readings=("picture", "linear", "enlarged"))
        entry = {"beam_fwhm_um": beam, "overlap_b": b, "axial_fwhm_um": gate}
        for reading in ("picture", "linear", "enlarged"):
            mo = summary_mo(got[reading])
            entry[reading] = {k: mo[k] for k in keys}
        caps = {r["lumen_um"]: r for r in got["picture"] if 5.0 <= r["lumen_um"] <= 8.0}
        entry["capillary_reading_over_plateau"] = {str(d): r["reading_over_plateau"] for d, r in caps.items()}
        entry["capillary_peak_over_plateau"] = {str(d): r["peak_over_plateau"] for d, r in caps.items()}
        entry["capillary_fwhm_um"] = {str(d): r["fwhm_um"] for d, r in caps.items()}
        # as Mo measured: pieces of 100 um of a picture with the nominal noise (no eye motion), enlarged
        noisy = vessel_tables(lumens, "angiovue_3mm", strengths=NOISY, changes=changes, angles=(10.0, 35.0), seeds=(1, 2), piece_um=100.0, readings=("enlarged",))["enlarged"]
        mo = summary_mo(noisy)
        entry["noisy_pieces_enlarged"] = {
            **{k: mo[k] for k in keys}, "widening_from_14um_mean_um": mo["widening_from_14um_mean_um"], "widening_below_10um_mean_um": mo["widening_below_10um_mean_um"],
            "sd_within_a_lumen_um": float(np.mean([r["derivative_um_sd"] for r in noisy])), "smallest_piece_width_um": float(min(r["derivative_um_min"] for r in noisy)),
            "widening_by_lumen_um": {str(r["lumen_um"]): r["widening_derivative_um"] for r in noisy},
        }  # fmt: skip
        rows.append(entry)
        print(f"grid beam {beam} B {b} gate {gate}: widening (enlarged reading) {entry['enlarged']['widening_mean_um']:.2f}, smallest {entry['enlarged']['smallest_width_um']:.1f}, 6 um reads {entry['capillary_reading_over_plateau']['6.0']:.3f}", flush=True)
    return {"rows": rows}


TESTS = {"mo": test_mo, "su": test_su, "yao": test_yao, "gao": test_gao, "flow": test_flow, "lumen": test_lumen, "grid": test_grid}

if __name__ == "__main__":
    out_path = Path(sys.argv[2])
    names = sys.argv[3:] or list(TESTS)
    results = json.loads(out_path.read_text()) if out_path.exists() else {}
    for name in names:
        start = time.time()
        results[name] = TESTS[name]()
        results[name]["seconds"] = round(time.time() - start, 1)
        out_path.write_text(json.dumps(results, indent=1, default=float) + "\n")
        print(f"{PROTO} {name}: {time.time() - start:.0f} s", flush=True)
