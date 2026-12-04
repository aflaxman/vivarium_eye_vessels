"""Straight channels of known lumen: the bench tests of the instrument model.

    widening      round vessels of known lumen in tissue: apparent width by the rule of Mo 2016
                  (extrema of the derivative of the mean cross-section), at half height, and by
                  the rule of Yao 2021 (bilinear upsampling, Otsu)
    plateau       the phantom of Su 2016: channels 8 to 64 um wide and 17 um deep, read as the
                  mean of the pixels above half maximum of the maximum projection
    background    a field without vessels: level and spread of the background
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import ndimage
from skimage.filters import threshold_otsu

import measure
import octa_instrument as oi


def parallel_vessels(lumens_um: list[float], depth_um: float, field_mm: float, tilt_deg: float = 7.0) -> tuple[pd.DataFrame, pd.DataFrame, np.ndarray]:
    """Long straight round vessels side by side, slightly tilted against the scan grid so that
    every sampling phase occurs along them. Returns nodes, segments and the x of each at y = 0 (mm)."""
    count = len(lumens_um)
    xs = (np.arange(count) - (count - 1) / 2) * field_mm / (count + 0.5)
    slope = np.tan(np.deg2rad(tilt_deg))
    half = 0.75 * field_mm
    nodes, segments = [], []
    for i, (x0, lumen) in enumerate(zip(xs, lumens_um)):
        nodes.append({"x": x0 - slope * half, "y": -half, "depth": depth_um / 1000.0})
        nodes.append({"x": x0 + slope * half, "y": half, "depth": depth_um / 1000.0})
        segments.append({"a": 2 * i, "b": 2 * i + 1, "radius": lumen / 2000.0, "kind": oi.CAPILLARY, "bed": 1, "flow": np.nan, "speed": np.nan})
    return pd.DataFrame(nodes), pd.DataFrame(segments), xs


def cross_sections(picture: np.ndarray, um: float, xs_mm: np.ndarray, field_mm: float, tilt_deg: float = 7.0, reach_um: float = 60.0) -> list[np.ndarray]:
    """Mean cross-section of each vessel over the middle 60 % of the field, 1 um steps, out to reach_um on both sides."""
    n = picture.shape[0]
    theta = np.deg2rad(tilt_deg)
    direction = np.array([np.sin(theta), np.cos(theta)])  # (x, y) along the vessel
    normal = np.array([np.cos(theta), -np.sin(theta)])
    along = np.linspace(-0.3 * field_mm, 0.3 * field_mm, 400) * 1000.0
    across = np.arange(-reach_um, reach_um + 0.5, 1.0)
    profiles = []
    for x0 in xs_mm:
        x = 1000.0 * x0 + along[:, None] * direction[0] + across[None, :] * normal[0]
        y = along[:, None] * direction[1] + across[None, :] * normal[1]
        col = (x + 500.0 * field_mm) / um - 0.5
        row = (500.0 * field_mm - y) / um - 0.5
        profiles.append(ndimage.map_coordinates(picture.astype(float), [row, col], order=1).mean(axis=0))
    return profiles


def otsu_width(picture: np.ndarray, um: float, xs_mm: np.ndarray, field_mm: float, tilt_deg: float = 7.0) -> list[float]:
    """Width after bilinear upsampling to 0.8 um and a global Otsu threshold (Yao 2021): area of
    the binary vessel over its length, in a band round each vessel."""
    factor = um / 0.8
    big = ndimage.zoom(picture.astype(float), factor, order=1, grid_mode=True, mode="nearest")
    binary = big > threshold_otsu(big)
    n = big.shape[0]
    yy, xx = np.mgrid[:n, :n]
    x = (xx + 0.5) * 0.8 - 500.0 * field_mm
    y = 500.0 * field_mm - (yy + 0.5) * 0.8
    theta = np.deg2rad(tilt_deg)
    widths = []
    for x0 in xs_mm:
        offset = (x - 1000.0 * x0) * np.cos(theta) - y * np.sin(theta)
        along = (x - 1000.0 * x0) * np.sin(theta) + y * np.cos(theta)
        band = (np.abs(offset) < 70.0) & (np.abs(along) < 300.0 * field_mm)
        widths.append(float(binary[band].sum() * 0.8**2 / (600.0 * field_mm)))
    return widths


def widening(preset: oi.Preset, lumens_um: list[float], depth_um: float = 45.0, noisy: bool = False, seed: int = 3, slab: str = "all") -> list[dict]:
    """Apparent width of round vessels of the given lumens, one field per three vessels."""
    layers = oi.LayerModel()
    rows = []
    for start in range(0, len(lumens_um), 3):
        group = lumens_um[start : start + 3]
        nodes, segments, xs = parallel_vessels(group, max(depth_um, 0.5 * max(group) + 5.0), preset.field_mm)
        reach = max(60.0, 0.5 * max(group) + 45.0)
        strengths = oi.Strengths() if noisy else oi.Strengths.clean()
        strengths.motion, strengths.blink = 0.0, 0.0
        out = oi.render(nodes, segments, layers, preset, seed=seed, strengths=strengths, slabs=(slab,))
        entry = out["slabs"][slab]
        um = out["acquired"]["pitch_um"]
        for lumen, profile_dec, profile_pic, otsu in zip(
            group,
            cross_sections(entry["decorrelation"], um, xs, preset.field_mm, reach_um=reach),
            cross_sections(entry["picture"], 1000.0 * preset.field_mm / preset.export_px, xs, preset.field_mm, reach_um=reach),
            otsu_width(entry["decorrelation"], um, xs, preset.field_mm),
        ):
            m = measure.profile_measures(profile_dec)
            p = measure.profile_measures(profile_pic)
            rows.append(
                {
                    "lumen_um": lumen,
                    "peak": float(profile_dec.max()),
                    "fwhm_um": m["fwhm_um"] if m else float("nan"),
                    "derivative_um": m["derivative_um"] if m else float("nan"),
                    "otsu_um": otsu,
                    "picture_fwhm_um": p["fwhm_um"] if p else float("nan"),
                    "picture_derivative_um": p["derivative_um"] if p else float("nan"),
                }
            )
    return rows


def su_phantom(preset: oi.Preset, widths_um: tuple[float, ...] = (8, 12, 24, 32, 64), step_um: float = 11.5, depth_um: tuple[float, float] = (40.0, 57.0)) -> dict:
    """The phantom of Su 2016 on the bench: beam 8.6 um, the given sampling step, channels 17 um
    deep; value of a channel = mean of the pixels above half of its maximum (maximum projection)."""
    scans = 96
    bench = oi.replace(
        preset,
        name=preset.name + "_bench",
        field_mm=scans * step_um / 1000.0,
        a_scans=scans,
        b_scans=scans,
        export_px=scans,
        beam_fwhm_um=8.6,
        volumes=1,
    )
    layers = oi.LayerModel(uniform_reflectance=oi.REFERENCE_REFLECTANCE)  # the phantom is one material
    empty_nodes = pd.DataFrame({"x": [9.0, 9.1], "y": [9.0, 9.1], "depth": [0.05, 0.05]})
    empty_segments = pd.DataFrame({"a": [0], "b": [1], "radius": [0.003], "kind": [3], "bed": [1], "flow": [np.nan], "speed": [np.nan]})
    values = {}
    for width in widths_um:
        # several sub-pixel positions of the channel against the sampling grid
        collected = []
        for shift in np.linspace(0.0, step_um, 9)[:-1]:
            channel = {"x_um": shift, "width_um": float(width), "top_um": depth_um[0], "bottom_um": depth_um[1]}
            out = oi.render(empty_nodes, empty_segments, layers, bench, seed=0, strengths=oi.Strengths.clean(), slabs=("all",), phantom=[channel])
            picture = out["slabs"]["all"]["decorrelation"]
            collected.append(picture[picture > 0.5 * picture.max()])
        values[float(width)] = float(np.concatenate(collected).mean())
    return values
