"""Slabs by bed label through the instrument prototype, second form: vessels by their label,
tissue by the preset's own slabs.

The instrument makes a volume and projects the voxels of a slab.  A bed label says to which
slab a vessel belongs, not a voxel of tissue.  So:

    tissue        every voxel belongs to the slab that the preset's own rule gives it in the
                  instrument's own layer model (flat layers with a pit inside the avascular
                  zone of the network: the recipe of the instrument's designer for the stand-in).
                  The background of a slab, in the zone and between vessels, is therefore the
                  one the preset was fitted with.
    vessels       a voxel in which the beam and the gate see lumen (1 % or more of the voxel)
                  belongs to the slab of the vessels seen most in it: beds 0 and 1 to the
                  superficial slab, beds 2 and 3 to the deep slab, wherever the voxel lies.
    label 4       a piece of a connecting vessel counts with the beds above or below it by the
                  place of its middle relative to the surface midway between the beds
                  (panel_slabs.surfaces).

How much lumen each group of beds puts into each voxel is computed by the instrument's own
acquisition (same beam, scan pattern, gate, seed and scan plan, so motion displaces it as it
displaces the picture), run on the segments of that group alone without noise.

The slabs are projected and exported by the instrument's own functions (project, export); for
the preset's own masks this gives exactly what its en_face gives (checked on every render).
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd
from scipy import ndimage

import octa_instrument as oi
import panel_slabs

LUMEN_SHARE = 0.01  # a voxel with this share of lumen in the beam and gate is a vessel voxel
GROUPS = ("superficial_beds", "intermediate_bed", "deep_bed")


def segment_groups(nodes: pd.DataFrame, segments: pd.DataFrame, panel: panel_slabs.Surfaces) -> np.ndarray:
    """0: beds 0 and 1, 1: bed 2, 2: bed 3; pieces with label 4 by the depth of their middle."""
    xa, ya, za = (nodes[c].reindex(segments["a"]).to_numpy(float) for c in ("x", "y", "depth"))
    xb, yb, zb = (nodes[c].reindex(segments["b"]).to_numpy(float) for c in ("x", "y", "depth"))
    x, y, z = 0.5 * (xa + xb), 0.5 * (ya + yb), 500.0 * (za + zb)
    bed = segments["bed"].to_numpy(int)
    if not np.isin(bed, (0, 1, 2, 3, 4)).all():
        raise ValueError("unknown bed label")
    group = np.select([bed <= 1, bed == 2, bed == 3], [0, 1, 2], default=-1)
    four = bed == 4
    upper = panel.at(panel.between, x[four], y[four])
    lower = np.maximum(panel.at(panel.between23, x[four], y[four]), upper)
    group[four] = np.where(z[four] < upper, 0, np.where(z[four] < lower, 1, 2))
    return group


def layers_for(meta: dict) -> oi.LayerModel:
    radius = min(r for _, r in meta["avascular_zone_outline_deg_mm"])
    return oi.LayerModel(pit_radii_mm=(0.75 * radius, 0.98 * radius))


def render(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict,
    preset: oi.Preset,
    centre: tuple[float, float],
    seed: int,
    strengths: oi.Strengths | None = None,
) -> dict:
    """Pictures on the device grid and what was done.  The tables are read, never changed."""
    if preset.volumes != 1 or preset.removal != "residual":
        raise ValueError("written for presets with one volume and removal by its result")
    strengths = oi.Strengths() if strengths is None else strengths
    layers = layers_for(meta)
    panel = panel_slabs.surfaces(nodes, segments)
    group = segment_groups(nodes, segments, panel)

    net = oi.prepare(nodes, segments, centre, preset.field_mm, 0.1)
    acquired = oi.acquire(net, layers, preset, centre, seed, strengths)
    volume = acquired["volumes"][0]
    events = [volume["plan"]["events"]]

    # lumen that the beam and the gate see in every voxel, per group of beds
    quiet = replace(strengths, noise=0.0, speckle=0.0, line_noise=0.0, replica=0.0)
    axial = preset.axial_fwhm_um / 2.3548 / oi.BIN_UM
    seen = []
    for index in range(len(GROUPS)):
        part = segments[group == index].assign(speed=np.nan)
        got = oi.acquire(oi.prepare(nodes, part, centre, preset.field_mm, 0.1), layers, preset, centre, seed, quiet)
        if got["volumes"][0]["plan"]["events"] != events[0]:
            raise ValueError("the scan plans differ")
        seen.append(ndimage.gaussian_filter1d(got["lumen"][0], axial, axis=0, mode="constant"))
        del got

    rules = preset.slabs
    device_superficial = oi.slab_mask(layers, rules["superficial"], acquired)
    device_deep = oi.slab_mask(layers, rules["deep_complex"], acquired)
    top = layers.boundary(rules["superficial"][0][0], acquired["x_mm"], acquired["y_mm"]) + rules["superficial"][0][1]
    below_top = acquired["depth_um"][:, None, None] >= top[None]

    def masks(upper: np.ndarray, lower: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        upper_owned = (upper >= LUMEN_SHARE) & (upper >= lower)
        lower_owned = (lower >= LUMEN_SHARE) & (lower > upper)
        return ((device_superficial & ~lower_owned) | upper_owned) & below_top, ((device_deep & ~upper_owned) | lower_owned) & below_top

    def leak(wrong: np.ndarray, mask: np.ndarray) -> float:
        """Of the lumen of a group, seen at its strongest per A-scan, the share that is seen in the slab it does not belong to."""
        total = float(wrong.max(axis=0).sum())
        return float(np.where(mask, wrong, 0.0).max(axis=0).sum() / total) if total > 0 else 0.0

    compositions = {
        # the panel: superficial = beds 0, 1; deep = beds 2, 3
        "panel": (("superficial", "deep_complex"), seen[0], np.maximum(seen[1], seen[2])),
        # for the side pictures: superficial = beds 0, 1, 2; deep = bed 3
        "intermediate_in_superficial": (("superficial_with_intermediate", "deep_bed_alone"), np.maximum(seen[0], seen[1]), seen[2]),
    }
    out = {"pictures": {}, "decorrelation": {}, "events": events, "diagnostics": {}}
    for name, (slab_names, upper, lower) in compositions.items():
        mask_upper, mask_lower = masks(upper, lower)
        for slab, mask in zip(slab_names, (mask_upper, mask_lower)):
            out["decorrelation"][slab] = oi.project(volume["residual"], mask, preset.projection)
        out["diagnostics"][name] = {
            "lumen_of_lower_beds_seen_in_upper_slab": leak(lower, mask_upper),
            "lumen_of_upper_beds_seen_in_lower_slab": leak(upper, mask_lower),
            "lumen_of_lower_beds_seen_in_lower_slab": leak(lower, mask_lower),
            "lumen_of_upper_beds_seen_in_upper_slab": leak(upper, mask_upper),
            "voxels_moved_to_lower_slab": int((mask_lower & ~device_deep).sum()),
            "voxels_moved_to_upper_slab": int((mask_upper & ~device_superficial).sum()),
            "voxels_of_device_upper_slab": int(device_superficial.sum()),
            "voxels_of_device_lower_slab": int(device_deep.sum()),
        }
        if name == "panel":
            out["decorrelation"]["deep_complex_no_removal"] = oi.project(volume["with_replica"], mask_lower, preset.projection)
    # the preset's own slabs, cut by depth in the instrument's flat layers (for reference), and the check
    out["decorrelation"]["device_superficial"] = oi.project(volume["residual"], device_superficial, preset.projection)
    out["decorrelation"]["device_deep_complex"] = oi.project(volume["residual"], device_deep, preset.projection)
    for slab, key in (("superficial", "device_superficial"), ("deep_complex", "device_deep_complex")):
        if not np.array_equal(oi.en_face(acquired, layers, preset, slab)["picture"], out["decorrelation"][key]):
            raise ValueError(f"{slab}: the projection here differs from the instrument's own")
    for slab, picture in out["decorrelation"].items():
        out["pictures"][slab] = oi.export(picture, preset)
    lengths = panel_slabs.lumen_samples(nodes, segments)
    out["length_mm_by_bed_and_group"] = {
        int(bed): {GROUPS[g]: float(lengths["length"][(lengths["bed"] == bed) & (group[lengths["row"]] == g)].sum() / 1000.0) for g in range(3)}
        for bed in sorted(set(lengths["bed"].tolist()))
    }
    out["pit_radii_mm"] = list(layers.pit_radii_mm)
    return out
