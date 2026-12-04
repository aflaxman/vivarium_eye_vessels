"""The avascular zone and the capillaries about it, measured on the graph.

The zone is what a grader outlines on an image of all beds: the vessel-free region about
the fovea, bounded by the innermost capillaries. Here every vessel of the graph is drawn
with its lumen on a 3 um raster and the free region that holds the fovea is taken.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage import measure

PIXEL = 0.003  # mm


def raster(nodes: pd.DataFrame, segs: pd.DataFrame, half: float, pick: np.ndarray | None = None, pixel: float = PIXEL) -> np.ndarray:
    """True where a lumen of the chosen segments lies, in the window of +-half about the fovea."""
    size = int(round(2 * half / pixel))
    xy = nodes[["x", "y"]].to_numpy()
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    use = (np.abs(xy[a]) < half + 0.05).all(axis=1)
    if pick is not None:
        use &= pick
    canvas = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(canvas)
    radius = segs["radius"].to_numpy()
    for i in np.flatnonzero(use):
        u0, v0 = (xy[a[i], 0] + half) / pixel, (half - xy[a[i], 1]) / pixel
        u1, v1 = (xy[b[i], 0] + half) / pixel, (half - xy[b[i], 1]) / pixel
        draw.line([(u0, v0), (u1, v1)], fill=255, width=max(1, int(round(2 * radius[i] / pixel))))
    return np.asarray(canvas) > 0


def zone(nodes: pd.DataFrame, segs: pd.DataFrame, half: float = 0.75) -> dict:
    """Area (mm^2), perimeter (mm), acircularity, axis ratio and direction of the long axis
    (degrees from the horizontal) of the vessel-free region about the fovea."""
    lumen = raster(nodes, segs, half)
    labels, _ = ndimage.label(~lumen)
    centre = lumen.shape[0] // 2
    label = labels[centre, centre]
    if label == 0:  # a vessel lies on the foveal centre: take the nearest free pixel
        dist, index = ndimage.distance_transform_edt(lumen, return_indices=True)
        label = labels[index[0][centre, centre], index[1][centre, centre]]
    region = labels == label
    closed = not (region[0].any() or region[-1].any() or region[:, 0].any() or region[:, -1].any())
    area = float(region.sum()) * PIXEL**2
    # the outline: the region smoothed by 1.5 pixels, so that the staircase of the raster does not count
    smooth = ndimage.gaussian_filter(region.astype(float), 1.5)
    contours = measure.find_contours(smooth, 0.5)
    outline = max(contours, key=len)
    step = np.diff(np.vstack([outline, outline[:1]]), axis=0)
    perimeter = float(np.hypot(step[:, 0], step[:, 1]).sum()) * PIXEL
    rows, cols = np.nonzero(region)
    x, y = (cols - cols.mean()) * PIXEL, -(rows - rows.mean()) * PIXEL
    cov = np.cov(np.vstack([x, y]))
    values, vectors = np.linalg.eigh(cov)
    long_axis = vectors[:, 1]
    angle = float(np.degrees(np.arctan2(long_axis[1], long_axis[0])))
    angle = (angle + 90.0) % 180.0 - 90.0
    # the polygon through the innermost vessel in 72 directions from the centroid of the region
    cy, cx = rows.mean(), cols.mean()
    edge_r, edge_c = outline[:, 0] - cy, outline[:, 1] - cx
    bearing = np.arctan2(-edge_r, edge_c)
    distance = np.hypot(edge_r, edge_c) * PIXEL
    sector = np.floor((bearing + np.pi) / (2 * np.pi) * 72).astype(int) % 72
    inner = np.full(72, np.inf)
    np.minimum.at(inner, sector, distance)
    inner = np.where(np.isfinite(inner), inner, np.nanmean(inner[np.isfinite(inner)]))
    mid = -np.pi + (np.arange(72) + 0.5) * 2 * np.pi / 72
    px, py = inner * np.cos(mid), inner * np.sin(mid)
    polygon_area = 0.5 * float(np.abs(np.sum(px * np.roll(py, -1) - py * np.roll(px, -1))))
    polygon_perimeter = float(np.hypot(px - np.roll(px, -1), py - np.roll(py, -1)).sum())
    # the outline as a 10 um instrument and a grader would draw it: the region opened and closed by 15 um
    ball = np.hypot(*np.mgrid[-5:6, -5:6]) <= 5
    coarse = ndimage.binary_closing(ndimage.binary_opening(region, ball), ball)
    coarse_contours = measure.find_contours(ndimage.gaussian_filter(coarse.astype(float), 3.0), 0.5)
    coarse_outline = max(coarse_contours, key=len) if coarse_contours else outline
    cstep = np.diff(np.vstack([coarse_outline, coarse_outline[:1]]), axis=0)
    coarse_perimeter = float(np.hypot(cstep[:, 0], cstep[:, 1]).sum()) * PIXEL
    coarse_area = float(coarse.sum()) * PIXEL**2
    return {
        "polygon72_area": polygon_area,
        "polygon72_acircularity": polygon_perimeter / (2.0 * np.sqrt(np.pi * polygon_area)),
        "coarse_area": coarse_area,
        "coarse_acircularity": coarse_perimeter / (2.0 * np.sqrt(np.pi * max(coarse_area, 1e-9))),
        "area": area,
        "perimeter": perimeter,
        "acircularity": perimeter / (2.0 * np.sqrt(np.pi * area)),
        "axis_ratio": float(np.sqrt(values[1] / values[0])),
        "axis_deg": angle,
        "effective_diameter_um": 2000.0 * float(np.sqrt(area / np.pi)),
        "horizontal_um": 1000.0 * float(region.any(axis=0).sum() * PIXEL),
        "vertical_um": 1000.0 * float(region.any(axis=1).sum() * PIXEL),
        "centroid": [float(cols.mean() * PIXEL - half), float(half - rows.mean() * PIXEL)],
        "closed": bool(closed),
        "region": region,
        "outline_px": outline,
    }


def largest_circle_um(nodes: pd.DataFrame, segs: pd.DataFrame, pick: np.ndarray, half: float = 0.75, within: float = 0.3) -> float:
    """Diameter (um) of the largest circle free of the chosen vessels whose centre lies
    within ``within`` mm of the fovea (the measure of Bonnin 2024, bed by bed)."""
    lumen = raster(nodes, segs, half, pick)
    dist = ndimage.distance_transform_edt(~lumen) * PIXEL
    size = lumen.shape[0]
    yy, xx = np.mgrid[:size, :size]
    near = np.hypot((xx - size / 2) * PIXEL, (yy - size / 2) * PIXEL) < within
    return 2000.0 * float(dist[near].max())


def ring_density(nodes: pd.DataFrame, segs: pd.DataFrame, region: np.ndarray, half: float, thinner_um: float = 15.0) -> dict:
    """Vessel length per area (mm per mm^2; all beds projected, vessels thinner than
    ``thinner_um``) in the rings that the adaptive optics studies used."""
    xy = nodes[["x", "y"]].to_numpy()
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    length = np.linalg.norm(xyz[a] - xyz[b], axis=1)
    mid = 0.5 * (xy[a] + xy[b])
    thin = 2000.0 * segs["radius"].to_numpy() < thinner_um
    from_centre = np.hypot(mid[:, 0], mid[:, 1])
    size = region.shape[0]
    beyond = ndimage.distance_transform_edt(~region) * PIXEL  # distance outside the zone
    col = np.clip(((mid[:, 0] + half) / PIXEL).astype(int), 0, size - 1)
    row = np.clip(((half - mid[:, 1]) / PIXEL).astype(int), 0, size - 1)
    seg_beyond = beyond[row, col]
    yy, xx = np.mgrid[:size, :size]
    pixel_r = np.hypot((xx + 0.5) * PIXEL - half, half - (yy + 0.5) * PIXEL)
    out = {}

    def density(seg_mask: np.ndarray, pixel_mask: np.ndarray) -> float:
        area = float(pixel_mask.sum()) * PIXEL**2
        return float(length[seg_mask & thin].sum() / area) if area > 0 else float("nan")

    inside_window = (np.abs(mid) < half).all(axis=1)
    out["edge_band_45um"] = density(inside_window & (seg_beyond > 0) & (seg_beyond <= 0.045), (beyond > 0) & (beyond <= 0.045))
    out["edge_band_45um_centred"] = density(inside_window & (seg_beyond <= 0.0225), (beyond <= 0.0225) & (ndimage.distance_transform_edt(region) * PIXEL <= 0.0225))
    for lo, hi in ((0.3, 0.4), (0.4, 0.8), (0.3, 0.8)):
        out[f"ring_{int(lo * 1000)}_{int(hi * 1000)}um"] = density((from_centre >= lo) & (from_centre < hi), (pixel_r >= lo) & (pixel_r < hi))
    for hi in (0.5, 0.75):
        out[f"edge_to_{int(hi * 1000)}um"] = density(inside_window & (seg_beyond > 0) & (from_centre < hi), (beyond > 0) & (pixel_r < hi))
    for k in range(7):  # 200 um rings from the edge of the zone (Rosen 2019)
        lo, hi = 0.2 * k, 0.2 * (k + 1)
        if hi + 0.5 > half:
            break
        out[f"from_edge_{int(lo * 1000)}_{int(hi * 1000)}um"] = density(inside_window & (seg_beyond > lo) & (seg_beyond <= hi), (beyond > lo) & (beyond <= hi))
    return out
