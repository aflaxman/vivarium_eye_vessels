"""A network through the copy of the instrument prototype (work/instrument, unchanged), slabs cut by depth.

The prototype cuts its slabs at flat depths (91 um and 200 um). Here every node gets a coded depth
so that these flat cuts are the device's own slab rule applied to the layer file of the network:
a node above the device's boundary between its slabs lies above 91 um, a node between that
boundary and the device's lower boundary between 91 and 200 um, anything deeper below 200 um.
Nothing of the instrument is changed or tuned.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "instrument"))
import instrument as oi  # noqa: E402

RULES = {
    # device: (boundary between the superficial and the deep slab, lower boundary of the deep slab), from the layer boundaries (mm)
    "triton": (lambda L: L["z_ipl_inl"] + 0.0156, lambda L: L["z_ipl_inl"] + 0.0702),  # Li 2018, Table 1
    "plex": (lambda L: 0.70 * L["z_opl_onl"], lambda L: L["z_rpe"] - 0.110),  # Zeiss: IPL := ILM + 70 % of ILM to OPL; OPL := RPE - 110 um
    "angiovue": (lambda L: L["z_ipl_inl"] - 0.009, lambda L: L["z_opl_onl"] + 0.009),  # Lavia 2019
    # by bed label, as the panel of round 1 cut its slabs: superficial = beds 0 and 1 (not a rule of depth)
}


def load(prefix):
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    layers = dict(np.load(f"{prefix}_layers.npz"))
    return nodes, segments, meta, layers


def at(layers, name_or_grid, x, y):
    grid = layers[name_or_grid] if isinstance(name_or_grid, str) else name_or_grid
    xs, ys = layers["x"], layers["y"]
    u = np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001)
    v = np.clip((y - ys[0]) / (ys[1] - ys[0]), 0, len(ys) - 1.001)
    return ndimage.map_coordinates(grid.astype(float), [v, u], order=1, mode="nearest")


def slab_coded(nodes, segments, layers, device, beds=None):
    """Nodes with depths coded for the flat cuts of the instrument prototype (see the module text)."""
    cut_fn, bottom_fn = RULES[device]
    x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    cut = at(layers, cut_fn(layers), x, y)
    bottom = np.maximum(at(layers, bottom_fn(layers), x, y), cut + 0.02)
    coded = np.where(z < cut, 0.091 * z / np.maximum(cut, 1e-6), 0.091 + 0.109 * (z - cut) / (bottom - cut))
    out = nodes.copy()
    out["depth"] = np.maximum(coded, 0.001)
    seg = segments if beds is None else segments[segments["bed"].isin(beds) | (segments["role"] == 0)]
    return out, seg.reset_index(drop=True)


LOSS = dict(
    share=0.5,  # of the length of the capillaries (vessels that are not drawn trees and thinner than 10 um) is dropped
    run_um=(30.0, 80.0),  # a vessel is lost or kept in runs of this length: a smooth field of the tissue with waves of twice that
    thin=0.5,  # weight of thinness (lumen below the mean, in standard deviations) against that field (unit variance)
    fast_axis=1.0,  # weight of running along the fast scan axis (x): cos^2 of the angle to it, less one half
)


def _mix(z):
    with np.errstate(over="ignore"):
        z = np.asarray(z, np.uint64) + np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return z ^ (z >> np.uint64(31))


def crude_loss(nodes, segments, seed, loss=None):
    """Which pieces a device would still show, crudely (the coordinator's note of 05:55: a real picture shows
    only part of the capillaries, dotted). NOT part of the generator and not of the instrument: a filter on the
    network for comparison pictures only. Kept: every drawn vessel and every vessel of 10 um or more. Of the
    rest, the pieces whose score lies under the quantile ``1 - share`` of all such pieces, where
    score = field(x, y) + thin * (mean lumen - lumen) / sd + fast_axis * (cos^2(angle to x) - 1/2) and
    field is a sum of 24 plane waves of unit variance, wavelengths log-uniform between twice the two run
    lengths, directions and phases from a hash of (seed, wave number): fixed in the tissue."""
    L = dict(LOSS, **(loss or {}))
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    d = 2000.0 * segments["radius"].to_numpy()
    small = (segments["role"].to_numpy() != 0) & (d < 10.0)
    k = np.arange(24, dtype=np.uint64)
    key = _mix(np.uint64(int(seed)) ^ np.uint64(0xC0FFEE))
    u = lambda j: (_mix(key ^ _mix(k * np.uint64(3) + np.uint64(j))) >> np.uint64(11)).astype(float) / 9007199254740992.0
    lo, hi = 2e-3 * L["run_um"][0], 2e-3 * L["run_um"][1]
    wave = np.exp(np.log(lo) + (np.log(hi) - np.log(lo)) * u(0))
    ang, phase = 2 * np.pi * u(1), 2 * np.pi * u(2)
    field = np.zeros(len(a))
    for w, t, ph in zip(wave, ang, phase):
        field += np.cos(2 * np.pi / w * (np.cos(t) * mx + np.sin(t) * my) + ph)
    field *= np.sqrt(2.0 / 24)
    dx, dy = x[b] - x[a], y[b] - y[a]
    along = dx * dx / np.maximum(dx * dx + dy * dy, 1e-18)
    ds = d[small]
    score = field + L["thin"] * (ds.mean() - d) / max(ds.std(), 1e-9) + L["fast_axis"] * (along - 0.5)
    length = np.hypot(dx, dy)
    order = np.argsort(score[small])
    cum = np.cumsum(length[small][order])
    cut = score[small][order][np.searchsorted(cum, (1.0 - L["share"]) * cum[-1])]
    return ~small | (score <= cut)


def render(prefix, preset_name, seed=0, beds=None, strengths=None, centre=None, loss=None, lose=False):
    nodes, segments, meta, layers = load(prefix)
    if lose:
        segments = segments[crude_loss(nodes, segments, meta.get("seed", 0), loss)].reset_index(drop=True)
    preset = oi.PRESETS[preset_name]
    coded, seg = slab_coded(nodes, segments, layers, preset.device, beds)
    seg = seg.assign(speed=np.nan)  # flow is not solved in this round: every lumen at full signal
    scene = oi.Scene(coded, seg, meta, preset, centre=centre)
    shot = oi.render(scene, seed=seed, strengths=strengths)
    return shot


def label_coded(nodes, segments, layers):
    """Slabs by bed label, as the panel of round 1 cut them: beds 0 and 1 superficial, beds 2 and 3
    deep; a vessel between beds (label 4) by its depth against the surface 12 um above the IPL/INL border.
    Every piece gets two nodes of its own."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    bed = segments["bed"].to_numpy()
    cut_grid = layers["z_ipl_inl"] - 0.012

    def coded(ends):
        cut = at(layers, cut_grid, x[ends], y[ends])
        by_depth = np.where(z[ends] < cut, 0.05, 0.15)
        return np.where(bed <= 1, 0.05, np.where(bed <= 3, 0.15, by_depth))

    n = len(a)
    out_nodes = pd.DataFrame({"x": np.r_[x[a], x[b]], "y": np.r_[y[a], y[b]], "depth": np.r_[coded(a), coded(b)]})
    out_seg = segments.reset_index(drop=True).copy()
    out_seg["a"] = np.arange(n)
    out_seg["b"] = np.arange(n) + n
    return out_nodes, out_seg


def render_label(prefix, preset_name, seed=0, strengths=None, centre=None, loss=None, lose=False):
    nodes, segments, meta, layers = load(prefix)
    if lose:
        segments = segments[crude_loss(nodes, segments, meta.get("seed", 0), loss)].reset_index(drop=True)
    coded, seg = label_coded(nodes, segments, layers)
    seg = seg.assign(speed=np.nan)
    scene = oi.Scene(coded, seg, meta, oi.PRESETS[preset_name], centre=centre)
    return oi.render(scene, seed=seed, strengths=strengths)
