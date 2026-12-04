"""What can be measured on many eyes without growing them: the layer model and the avascular
zone of the capillaries.

The anatomy of a seed (landmarks, traits, the zone that the engine keeps free of arterioles
and venules) is drawn by ``plexus.anatomy`` in about a millisecond, without growing the
eye. The innermost capillaries of the superficial bed follow from that anatomy and from the
tissue-fixed streams alone, apart from the few places where an arteriole lies close enough
to the ring for its oxygen to empty a cell; ``measure.py`` checks that on the grown eyes.

    python population.py OUT.json [N_EYES]
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage import measure as sk

import interchange as ix
from beds import BED_CODE, MESH, RING, Field, round_corners
from layers import UM, Layers
from vivarium_eye_vessels.retina import plexus

SMALL = dict(tile=0.1, halo=0.1, tile_inset=0.05, margin=0.3)  # a small box is enough for the ring


def anatomy(seed: int) -> dict[str, Any]:
    return plexus.anatomy(np.random.default_rng(seed), plexus.parameters())


def zone_shape(mask: np.ndarray, pixel_mm: float) -> dict[str, float]:
    """Area, acircularity, axis ratio and direction of the long axis of a region given as a
    mask, as the papers define them: perimeter over that of the circle of equal area; ratio
    of the axes of the ellipse with the same second moments."""
    area = float(mask.sum()) * pixel_mm**2
    contour = max(sk.find_contours(mask.astype(float), 0.5), key=len)
    # the outline as a person or a device draws it: smoothed over about 20 um
    k = max(int(round(0.02 / pixel_mm)), 1)
    padded = np.vstack([contour[-k:], contour, contour[:k]])
    smooth = np.column_stack([np.convolve(padded[:, i], np.ones(2 * k + 1) / (2 * k + 1), mode="valid") for i in range(2)])
    step = np.diff(np.vstack([smooth, smooth[:1]]), axis=0)
    perimeter = float(np.hypot(step[:, 0], step[:, 1]).sum()) * pixel_mm
    rows, cols = np.nonzero(mask)
    y, x = -(rows - rows.mean()), cols - cols.mean()  # image rows run downward
    cov = np.cov(np.vstack([x, y]))
    values, vectors = np.linalg.eigh(cov)
    long_axis = vectors[:, 1]
    angle = float(np.degrees(np.arctan2(long_axis[1], long_axis[0])))
    angle = (angle + 90.0) % 180.0 - 90.0
    return dict(
        area_mm2=area,
        effective_diameter_um=float(2000.0 * np.sqrt(area / np.pi)),
        acircularity=perimeter / (2.0 * np.sqrt(np.pi * area)),
        axis_ratio=float(np.sqrt(values[1] / values[0])),
        long_axis_deg=angle,
        largest_circle_um=float(2000.0 * pixel_mm * ndimage.distance_transform_edt(mask).max()),
    )


def free_region(lines: np.ndarray, width_um: np.ndarray, half: float = 0.8, pixel_um: float = 2.0) -> tuple[np.ndarray, float]:
    """The vessel-free region round the foveal centre: vessels drawn with their lumens on a
    canvas of ``pixel_um``, then the connected background that holds the centre."""
    n = int(round(2000.0 * half / pixel_um))
    canvas = Image.new("L", (n, n), 0)
    draw = ImageDraw.Draw(canvas)
    scale = 1000.0 / pixel_um
    for (x0, y0, x1, y1), w in zip(lines, width_um):
        draw.line([((x0 + half) * scale, (half - y0) * scale), ((x1 + half) * scale, (half - y1) * scale)], fill=255,
                  width=max(int(round(w / pixel_um)), 1))
    vessel = np.asarray(canvas) > 0
    labels, _ = ndimage.label(~vessel)
    centre = labels[n // 2, n // 2]
    return (labels == centre) & (centre > 0), pixel_um * 1e-3


def planned_zone(seed: int, anat: dict[str, Any] | None = None) -> dict[str, float]:
    """The avascular zone of the superficial bed of an eye that is not grown."""
    anat = anat or anatomy(seed)
    field = Field({"anat": anat}, None, seed, (0.0, 0.0), 1.4, params=SMALL)
    field.vessel_distance = lambda xy, which: (np.full(len(xy), np.inf), np.zeros(len(xy)), np.zeros(len(xy), int), np.zeros(len(xy)))
    field.plexus_of("svp")
    e = field.g.edges()
    xy, _ = field.g.nodes()
    # (the corners of the plexus are rounded as they are when the capillaries are finished)
    xy = round_corners(xy, e["a"], e["b"], e["role"], np.ones(len(xy), bool))
    use = (e["bed"] == BED_CODE["svp"]) & np.isin(e["role"], (MESH, RING))
    lines = np.column_stack([xy[e["a"][use]], xy[e["b"][use]]])
    mask, pixel = free_region(lines, np.full(len(lines), field.traits["lumen_um"]))
    out = zone_shape(mask, pixel)
    out["touches_border"] = bool(mask[0].any() or mask[-1].any() or mask[:, 0].any() or mask[:, -1].any())
    return out


def layer_numbers(seed: int, anat: dict[str, Any]) -> dict[str, float]:
    lay = Layers(anat, seed)
    out: dict[str, float] = {}
    # central subfield (the 1 mm circle of the ETDRS grid): mean thickness of the whole retina
    r = np.sqrt(np.linspace(0.0, 0.25, 26)[1:] - 0.005)
    t = np.linspace(0.0, 2 * np.pi, 49)[:-1]
    rr, tt = np.meshgrid(r, t)
    x, y = (rr * np.cos(tt)).ravel(), (rr * np.sin(tt)).ravel()
    b = lay.boundaries(x, y)
    out["central_subfield_um"] = float(b["rpe"].mean() / UM)
    out["central_subfield_inner_um"] = float(b["opl"].mean() / UM)
    out["centre_um"] = float(lay.boundaries(np.array([0.0]), np.array([0.0]))["rpe"][0] / UM)
    # thickness of the inner retina where the innermost capillaries lie (Chui 2014: horizontal and vertical)
    for name, angles in (("horizontal", (0.0, np.pi)), ("vertical", (0.5 * np.pi, -0.5 * np.pi))):
        angle = np.array(angles)
        radius = lay.outline(angle)
        out[f"inner_at_edge_{name}_um"] = float(lay.boundaries(radius * np.cos(angle), radius * np.sin(angle))["opl"].mean() / UM)
    # the pit: depth from the rim to the centre and where the rim lies, along the horizontal
    xs = np.linspace(-2.2, 2.2, 881)
    total = lay.boundaries(xs, np.zeros_like(xs))["rpe"] / UM
    nasal, temporal = xs > 0, xs < 0
    rim_n, rim_t = xs[nasal][np.argmax(total[nasal])], xs[temporal][np.argmax(total[temporal])]
    out["pit_depth_um"] = float(0.5 * (total[nasal].max() + total[temporal].max()) - total[len(xs) // 2])
    out["pit_diameter_mm"] = float(rim_n - rim_t)
    slope = np.degrees(np.arctan(np.abs(np.gradient(total * UM, xs))))
    out["pit_steepest_slope_deg"] = float(slope[(xs > rim_t) & (xs < rim_n)].max())
    # the beds at places along the temporal meridian
    for ecc in (1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0):
        px, py = np.array([-ecc]), np.array([0.0])
        svp, icp, dcp = (float(lay.bed_depth(k, px, py)[0] / UM) for k in ("svp", "icp", "dcp"))
        out[f"svp_T{ecc:g}"], out[f"icp_T{ecc:g}"], out[f"dcp_T{ecc:g}"] = svp, icp, dcp
    # the nerve fibre layer: nearest capillaries to the fovea, and how far they reach along the arcade
    theta = np.linspace(0, 2 * np.pi, 361)[:-1]
    radius = np.linspace(0.3, 3.0, 271)
    rr, tt = np.meshgrid(radius, theta)
    thick = lay.nfl(rr * np.cos(tt), rr * np.sin(tt)) / UM
    has = thick > lay.p["rpc_threshold"]
    first = np.where(has.any(axis=1), radius[np.argmax(has, axis=1)], np.nan)
    out["nearest_rpc_to_fovea_mm"] = float(np.nanmin(first))
    out["nfl_2mm_nasal_um"] = float(lay.nfl(np.array([2.0]), np.array([0.0]))[0] / UM)
    gx, gy = np.meshgrid(np.linspace(-12, 6, 361), np.linspace(-8, 8, 321))
    far = lay.nfl(gx.ravel(), gy.ravel()) / UM > lay.p["rpc_threshold"]
    from_disc = np.hypot(gx.ravel() - lay.disc[0], gy.ravel() - lay.disc[1]) - lay.disc_radius
    temporal_side = gx.ravel() < lay.disc[0]
    out["rpc_reach_temporal_of_disc_edge_mm"] = float(from_disc[far & temporal_side].max())
    out["engine_zone_area_mm2"] = float(0.5 * np.trapezoid(lay.engine_outline(theta) ** 2, dx=theta[1] - theta[0]) * 360 / 359)
    out.update({f"trait_{k}": float(v) for k, v in lay.traits.items()})
    return out


def run(count: int = 220) -> dict[str, Any]:
    rows = []
    for seed in range(count):
        anat = anatomy(seed)
        row = dict(seed=seed, **planned_zone(seed, anat), **layer_numbers(seed, anat))
        rows.append(row)
    return dict(eyes=rows)


def summary(rows: list[dict[str, float]]) -> dict[str, Any]:
    keys = [k for k in rows[0] if k not in ("seed", "touches_border")]
    table = {k: np.array([row[k] for row in rows], dtype=float) for k in keys}
    out = {k: dict(mean=float(np.nanmean(v)), sd=float(np.nanstd(v)), median=float(np.nanmedian(v)), least=float(np.nanmin(v)),
                   most=float(np.nanmax(v)), p5=float(np.nanpercentile(v, 5)), p95=float(np.nanpercentile(v, 95))) for k, v in table.items()}
    area = table["area_mm2"]
    for other in ("central_subfield_um", "central_subfield_inner_um", "pit_depth_um", "pit_diameter_mm"):
        slope, intercept = np.polyfit(table[other], area, 1)
        out[f"area_against_{other}"] = dict(r=float(np.corrcoef(area, table[other])[0, 1]), slope=float(slope))
    out["long_axis_within_15_deg_of_horizontal_or_vertical"] = float(
        np.mean((np.abs(table["long_axis_deg"]) < 15) | (np.abs(table["long_axis_deg"]) > 75)))
    out["long_axis_iqr_deg"] = float(np.subtract(*np.percentile(table["long_axis_deg"], [75, 25])))
    out["eyes"] = len(rows)
    out["zones_that_touch_the_border_of_the_canvas"] = int(sum(bool(row["touches_border"]) for row in rows))
    return out


if __name__ == "__main__":
    out = sys.argv[1]
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 220
    result = run(count)
    result["summary"] = summary(result["eyes"])
    with open(out, "w") as handle:
        json.dump(result, handle, indent=1, default=float)
    s = result["summary"]
    for key in ("area_mm2", "effective_diameter_um", "acircularity", "axis_ratio", "long_axis_deg", "largest_circle_um", "central_subfield_um",
                "centre_um", "inner_at_edge_horizontal_um", "inner_at_edge_vertical_um", "pit_depth_um", "pit_diameter_mm", "pit_steepest_slope_deg", "svp_T1", "icp_T1", "dcp_T1",
                "nearest_rpc_to_fovea_mm", "rpc_reach_temporal_of_disc_edge_mm", "nfl_2mm_nasal_um", "engine_zone_area_mm2"):
        v = s[key]
        print(f"{key:36s} mean {v['mean']:8.3f}  sd {v['sd']:7.3f}  median {v['median']:8.3f}  range {v['least']:.3f} to {v['most']:.3f}")
    for key in s:
        if key.startswith("area_against"):
            print(key, s[key])
    print("long axis IQR", s["long_axis_iqr_deg"], "eyes", s["eyes"], "open zones", s["zones_that_touch_the_border_of_the_canvas"])
