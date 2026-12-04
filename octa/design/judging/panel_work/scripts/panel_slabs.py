"""Surfaces between the beds of a network, from its bed labels.

    between(x, y)     midway between the deepest lumen of beds 0 and 1 and the shallowest lumen
                      of beds 2 and 3 within 60 um of the place
    between23(x, y)   the same between beds 0-2 and bed 3
    below(x, y)       the deepest lumen of beds 2 and 3 within 60 um, plus a clearance

What the panel uses of this module: `surfaces` and `lumen_samples`.  The renderer of the panel
(panel_render.py) assigns vessels to slabs by their label and uses the surfaces only to decide
with which beds a piece of a connecting vessel (label 4) counts.

The rest (`PanelLayers`, `layers_for`, `rules_for`, `assignment`) is the first form of the
slab rule, which cut the slabs along `between`: it kept to the labels (99 to 100 % of the
length of every bed in the slab of its label) but made the deep slab two to three times as
thick as the preset's own, and with it the background brighter than the preset was fitted
with (LOG.md, 01:08 and 01:16).  It is kept for the record; its renders are in
../renders_surface_rule/, its render script in ../superseded/.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import ndimage

import octa_instrument as oi

CELL_MM = 0.02
REACH_CELLS = 3  # 60 um
CLEARANCE_UM = 10.0
SUPERFICIAL_BEDS = (0, 1)
DEEP_BEDS = (2, 3)


def lumen_samples(nodes: pd.DataFrame, segments: pd.DataFrame, step_um: float = 8.0) -> dict:
    """Points along every segment, no further apart than step_um: x, y (mm), z, radius (um),
    bed, the length each point stands for (um) and its segment row."""
    xa, ya, za = (nodes[c].reindex(segments["a"]).to_numpy(float) for c in ("x", "y", "depth"))
    xb, yb, zb = (nodes[c].reindex(segments["b"]).to_numpy(float) for c in ("x", "y", "depth"))
    length = 1000.0 * np.sqrt((xa - xb) ** 2 + (ya - yb) ** 2 + (za - zb) ** 2)
    count = np.maximum(2, np.ceil(length / step_um).astype(int) + 1)
    row = np.repeat(np.arange(len(segments)), count)
    first = np.cumsum(count) - count
    t = (np.arange(count.sum()) - first[row]) / (count[row] - 1)
    return {
        "x": xa[row] + t * (xb - xa)[row],
        "y": ya[row] + t * (yb - ya)[row],
        "z": 1000.0 * (za[row] + t * (zb - za)[row]),
        "r": 1000.0 * segments["radius"].to_numpy(float)[row],
        "bed": segments["bed"].to_numpy(int)[row],
        "kind": segments["kind"].to_numpy(int)[row],
        "length": (length / count)[row],
        "row": row,
    }


def _cell_extreme(x: np.ndarray, y: np.ndarray, value: np.ndarray, half: float, largest: bool) -> np.ndarray:
    n = int(round(2 * half / CELL_MM))
    i = np.floor((half - y) / CELL_MM).astype(int)  # row 0 at +y, as pictures are
    j = np.floor((x + half) / CELL_MM).astype(int)
    ok = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    flat, v = i[ok] * n + j[ok], value[ok]
    out = np.full(n * n, np.nan)
    order = np.argsort(v if largest else -v)
    out[flat[order]] = v[order]  # the last one written is the extreme
    return out.reshape(n, n)


def _spread(cells: np.ndarray, largest: bool) -> np.ndarray:
    """Extreme over the cells within REACH_CELLS; NaN where none of them holds a vessel."""
    yy, xx = np.mgrid[-REACH_CELLS : REACH_CELLS + 1, -REACH_CELLS : REACH_CELLS + 1]
    footprint = yy**2 + xx**2 <= REACH_CELLS**2
    if largest:
        out = ndimage.maximum_filter(np.where(np.isnan(cells), -np.inf, cells), footprint=footprint, mode="nearest")
    else:
        out = ndimage.minimum_filter(np.where(np.isnan(cells), np.inf, cells), footprint=footprint, mode="nearest")
    return np.where(np.isfinite(out), out, np.nan)


def _fill(surface: np.ndarray) -> np.ndarray:
    """Cells without a value take the mean of the valued cells round them (Gaussian weights of
    growing width), so that a surface runs on smoothly into places without vessels."""
    out = surface.copy()
    known = np.isfinite(surface)
    if not known.any():
        raise ValueError("No place holds vessels of both complexes.")
    values = np.where(known, surface, 0.0)
    for sigma in (3.0, 6.0, 12.0, 24.0, 48.0, 96.0):
        missing = ~np.isfinite(out)
        if not missing.any():
            break
        weight = ndimage.gaussian_filter(known.astype(float), sigma, mode="constant")
        mean = ndimage.gaussian_filter(values, sigma, mode="constant") / np.maximum(weight, 1e-12)
        take = missing & (weight > 0.02)
        out[take] = mean[take]
    missing = ~np.isfinite(out)
    if missing.any():
        index = ndimage.distance_transform_edt(missing, return_distances=False, return_indices=True)
        out = out[tuple(index)]
    return out


@dataclass
class Surfaces:
    """The surfaces of one network on a grid of CELL_MM cells (row 0 at +y), depths in um."""

    half_mm: float
    between: np.ndarray
    below: np.ndarray
    between23: np.ndarray
    parts: dict = field(default_factory=dict)

    def at(self, grid: np.ndarray, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        shape = np.broadcast(x_mm, y_mm).shape
        row = (self.half_mm - np.broadcast_to(y_mm, shape)) / CELL_MM - 0.5
        col = (np.broadcast_to(x_mm, shape) + self.half_mm) / CELL_MM - 0.5
        return ndimage.map_coordinates(grid, [row.ravel(), col.ravel()], order=1, mode="nearest").reshape(shape)


def _midway(top_of_lower: np.ndarray, bottom_of_upper: np.ndarray) -> np.ndarray:
    both = np.isfinite(top_of_lower) & np.isfinite(bottom_of_upper)
    mid = _fill(np.where(both, 0.5 * (top_of_lower + bottom_of_upper), np.nan))
    only_upper = np.isfinite(bottom_of_upper) & ~np.isfinite(top_of_lower)
    only_lower = np.isfinite(top_of_lower) & ~np.isfinite(bottom_of_upper)
    mid = np.where(only_upper, np.maximum(mid, bottom_of_upper + CLEARANCE_UM), mid)
    mid = np.where(only_lower, np.minimum(mid, top_of_lower - CLEARANCE_UM), mid)
    return ndimage.gaussian_filter(mid, 1.0, mode="nearest")


def surfaces(nodes: pd.DataFrame, segments: pd.DataFrame, half_mm: float = 2.0) -> Surfaces:
    s = lumen_samples(nodes, segments)
    upper = np.isin(s["bed"], SUPERFICIAL_BEDS)
    lower = np.isin(s["bed"], DEEP_BEDS)
    bed3 = s["bed"] == 3
    upper23 = np.isin(s["bed"], (0, 1, 2))
    bottom, top = s["z"] + s["r"], s["z"] - s["r"]
    cell = lambda pick, value, largest: _spread(_cell_extreme(s["x"][pick], s["y"][pick], value[pick], half_mm, largest), largest)
    upper_bottom = cell(upper, bottom, True)
    lower_top = cell(lower, top, False)
    lower_bottom = cell(lower, bottom, True)
    upper23_bottom = cell(upper23, bottom, True)
    bed3_top = cell(bed3, top, False)
    below = np.where(np.isfinite(lower_bottom), lower_bottom + CLEARANCE_UM, -np.inf)
    return Surfaces(
        half_mm=half_mm,
        between=_midway(lower_top, upper_bottom),
        below=below,
        between23=_midway(bed3_top, upper23_bottom),
        parts={"upper_bottom": upper_bottom, "lower_top": lower_top, "lower_bottom": lower_bottom},
    )


@dataclass
class PanelLayers(oi.LayerModel):
    """The instrument's layer model with the slab boundaries of the panel added."""

    panel: Surfaces | None = None
    device_cut: tuple = ("IPL_INL", 0.0)  # the preset's own boundary between its two slabs
    device_bottom: tuple = ("OPL_ONL", 0.0)  # the preset's own lower boundary of its deep slab

    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        if name in ("PANEL_CUT", "PANEL_CUT23"):
            device = super().boundary(self.device_cut[0], x_mm, y_mm) + self.device_cut[1]
            grid = self.panel.between if name == "PANEL_CUT" else self.panel.between23
            return np.minimum(device, self.panel.at(grid, x_mm, y_mm))
        if name == "PANEL_BOTTOM":
            device = super().boundary(self.device_bottom[0], x_mm, y_mm) + self.device_bottom[1]
            # the deepest lumen near the place (nearest cell: the grid holds -inf where there is none)
            shape = np.broadcast(x_mm, y_mm).shape
            n = self.panel.below.shape[0]
            row = np.clip(np.floor((self.panel.half_mm - np.broadcast_to(y_mm, shape)) / CELL_MM).astype(int), 0, n - 1)
            col = np.clip(np.floor((np.broadcast_to(x_mm, shape) + self.panel.half_mm) / CELL_MM).astype(int), 0, n - 1)
            return np.maximum(device, self.panel.below[row, col])
        return super().boundary(name, x_mm, y_mm)


def layers_for(meta: dict, preset: oi.Preset, panel: Surfaces) -> PanelLayers:
    """Flat layers with a pit inside the avascular zone of the network (the recipe of the
    instrument's designer for the stand-in: `measure_render.standin_layers`)."""
    radius = min(r for _, r in meta["avascular_zone_outline_deg_mm"])
    return PanelLayers(
        pit_radii_mm=(0.75 * radius, 0.98 * radius),
        panel=panel,
        device_cut=preset.slabs["superficial"][1],
        device_bottom=preset.slabs["deep_complex"][1],
    )


def rules_for(preset: oi.Preset) -> dict:
    top = preset.slabs["superficial"][0]
    return {
        "superficial": (top, ("PANEL_CUT", 0.0)),
        "deep_complex": (("PANEL_CUT", 0.0), ("PANEL_BOTTOM", 0.0)),
        # side pictures, not in the panel: the intermediate bed in the superficial slab
        "superficial_with_intermediate": (top, ("PANEL_CUT23", 0.0)),
        "deep_bed_alone": (("PANEL_CUT23", 0.0), ("PANEL_BOTTOM", 0.0)),
    }


def assignment(nodes: pd.DataFrame, segments: pd.DataFrame, layers: PanelLayers, preset: oi.Preset, rules: dict) -> dict:
    """How well the surfaces keep to the labels: of the lumen length of each bed, the share
    whose axis lies in the superficial slab, in the deep slab, above both or below both."""
    s = lumen_samples(nodes, segments)
    top = layers.boundary(rules["superficial"][0][0], s["x"], s["y"]) + rules["superficial"][0][1]
    cut = layers.boundary("PANEL_CUT", s["x"], s["y"])
    bottom = layers.boundary("PANEL_BOTTOM", s["x"], s["y"])
    where = np.where(s["z"] < top, 0, np.where(s["z"] < cut, 1, np.where(s["z"] < bottom, 2, 3)))
    out = {}
    for bed in sorted(set(s["bed"].tolist())):
        pick = s["bed"] == bed
        total = s["length"][pick].sum()
        out[int(bed)] = {
            "length_mm": float(total / 1000.0),
            "above_slabs": float(s["length"][pick & (where == 0)].sum() / total),
            "superficial": float(s["length"][pick & (where == 1)].sum() / total),
            "deep": float(s["length"][pick & (where == 2)].sum() / total),
            "below_slabs": float(s["length"][pick & (where == 3)].sum() / total),
        }
    return out
