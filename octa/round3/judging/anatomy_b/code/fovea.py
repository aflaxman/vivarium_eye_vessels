"""The avascular zone of a network and the densities about it, by the judge's definitions.

Zone (plexuses_verified.md rows 20 to 25): the vessel-free region that holds the foveal centre
when the centrelines of the chosen vessels are projected en face; its outline is the polygon
through the innermost capillaries. Area is the area of that region; acircularity is perimeter
over 2 sqrt(pi area); the axis ratio is that of the ellipse with the same second moments.
The outline is taken at two scales: 2 um (the polygon itself) and 10 um (what an outline on
an image with pixels of 10 um can follow). `gap` closes openings of the ring narrower than
that many mm before the region is taken (0: the exact face of the projected graph).
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage
from skimage import measure

import netlib as nl

PX = 0.001  # mm
HALF = 1.0  # mm, half side of the raster about the fovea


def zone_region(net: nl.Net, seg_mask: np.ndarray, gap: float = 0.0, centre: tuple[float, float] = (0.0, 0.0)) -> tuple[np.ndarray | None, dict]:
    box = (centre[0] - HALF, centre[1] - HALF, centre[0] + HALF, centre[1] + HALF)
    lines = nl.raster(net, seg_mask, box, PX, half_width=0.75 * PX)
    n = lines.shape[0]
    info: dict = {"gap_um": 1000 * gap}
    free = ~lines
    distance = ndimage.distance_transform_edt(free) * PX
    if gap > 0:
        free = distance > gap / 2
    labels, _ = ndimage.label(free)
    # the centre of the zone: the point of the central 0.2 mm that is farthest from every vessel
    c0 = n // 2
    w = int(0.1 / PX)
    window = distance[c0 - w : c0 + w + 1, c0 - w : c0 + w + 1]
    j, i = np.unravel_index(np.argmax(window), window.shape)
    seed_label = labels[c0 - w + j, c0 - w + i]
    if seed_label == 0:
        info["closed"] = False
        info["why"] = "no vessel-free place within 0.1 mm of the foveal centre"
        return None, info
    region = labels == seed_label
    touches = region[0].any() or region[-1].any() or region[:, 0].any() or region[:, -1].any()
    if gap > 0:
        region = ndimage.distance_transform_edt(~region) * PX <= gap / 2
        region &= ~lines
    info["closed"] = not bool(touches)
    if touches:
        info["why"] = "the vessel-free region about the fovea runs out of the 2 mm raster: the ring is open"
        return None, info
    return region, info


def outline_measures(region: np.ndarray, sigma_um: float) -> dict:
    smooth = ndimage.gaussian_filter(region.astype(float), sigma_um / 1000 / PX)
    contours = measure.find_contours(smooth, 0.5)
    if not contours:
        return {}
    contour = max(contours, key=len)
    d = np.diff(np.vstack([contour, contour[:1]]), axis=0)
    perimeter = float(np.hypot(d[:, 0], d[:, 1]).sum() * PX)
    x, y = contour[:, 1], contour[:, 0]
    area = float(0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) * PX * PX)
    return {"area_mm2": area, "perimeter_mm": perimeter, "acircularity": perimeter / (2 * np.sqrt(np.pi * area))}


def zone_measures(region: np.ndarray, centre: tuple[float, float] = (0.0, 0.0)) -> dict:
    n = region.shape[0]
    jj, ii = np.nonzero(region)
    x = centre[0] - HALF + (ii + 0.5) * PX
    y = centre[1] - HALF + (jj + 0.5) * PX
    area = float(len(ii) * PX * PX)
    cx, cy = x.mean(), y.mean()
    cov = np.cov(np.vstack([x - cx, y - cy]))
    values, vectors = np.linalg.eigh(cov)
    major = vectors[:, 1]
    angle = float(np.degrees(np.arctan2(major[1], major[0])))
    angle = (angle + 90) % 180 - 90
    distance = ndimage.distance_transform_edt(region) * PX
    radial = np.hypot(x, y)
    return {
        "area_mm2": area,
        "effective_diameter_um": float(2000 * np.sqrt(area / np.pi)),
        "centroid_mm": [float(cx), float(cy)],
        "axis_ratio": float(np.sqrt(values[1] / values[0])),
        "long_axis_deg_from_horizontal": angle,
        "largest_inscribed_circle_um": float(2000 * distance.max()),
        "outline_2um": outline_measures(region, 2.0),
        "outline_10um": outline_measures(region, 10.0),
        "nearest_vessel_to_foveal_centre_um": None,
        "farthest_point_of_zone_from_centre_um": float(1000 * radial.max()),
    }


def band_density(
    net: nl.Net,
    region: np.ndarray,
    p: nl.Pieces,
    weights: dict[str, np.ndarray],
    bands_um: list[tuple[float, float]],
    centre: tuple[float, float] = (0.0, 0.0),
) -> dict:
    """Length per area in bands of distance from the outline of the zone (outside it)."""
    distance = ndimage.distance_transform_edt(~region) * PX * 1000  # um, 0 inside the zone
    n = region.shape[0]
    i = np.floor((p.x - (centre[0] - HALF)) / PX).astype(int)
    j = np.floor((p.y - (centre[1] - HALF)) / PX).astype(int)
    ok = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    d_piece = np.full(len(p.x), np.inf)
    d_piece[ok] = distance[j[ok], i[ok]]
    out = {}
    for lo, hi in bands_um:
        band = (distance > lo) & (distance <= hi) if lo > 0 else (~region) & (distance <= hi)
        area = band.sum() * PX * PX
        pick = (d_piece > lo) & (d_piece <= hi) if lo > 0 else ok & (d_piece <= hi) & ~_inside(region, i, j, ok)
        out[f"{lo:g}-{hi:g}um"] = {"area_mm2": float(area)} | {name: float(w[pick].sum() / area) for name, w in weights.items()}
    return out


def _inside(region: np.ndarray, i: np.ndarray, j: np.ndarray, ok: np.ndarray) -> np.ndarray:
    inside = np.zeros(len(i), bool)
    inside[ok] = region[j[ok], i[ok]]
    return inside


def annulus_density(p: nl.Pieces, weights: dict[str, np.ndarray], rings_um: list[tuple[float, float]], centre: tuple[float, float] = (0.0, 0.0)) -> dict:
    r = np.hypot(p.x - centre[0], p.y - centre[1]) * 1000
    out = {}
    for lo, hi in rings_um:
        area = np.pi * (hi * hi - lo * lo) * 1e-6
        pick = (r >= lo) & (r < hi)
        out[f"{lo:g}-{hi:g}um"] = {name: float(w[pick].sum() / area) for name, w in weights.items()}
    return out


def polygon_from_meta(meta: dict) -> np.ndarray | None:
    """The outline of the avascular zone that the design declares, as (n, 2) points in mm."""
    if "avascular_zone_outline_mm" in meta:
        return np.asarray(meta["avascular_zone_outline_mm"], float)
    if "avascular_zone_outline_deg_mm" in meta:
        table = np.asarray(meta["avascular_zone_outline_deg_mm"], float)
        theta = np.radians(table[:, 0])
        return np.column_stack([table[:, 1] * np.cos(theta), table[:, 1] * np.sin(theta)])
    return None


def points_in_polygon(x: np.ndarray, y: np.ndarray, polygon: np.ndarray) -> np.ndarray:
    inside = np.zeros(len(x), bool)
    px, py = polygon[:, 0], polygon[:, 1]
    qx, qy = np.roll(px, -1), np.roll(py, -1)
    for k in range(len(px)):
        cross = ((py[k] > y) != (qy[k] > y)) & (x < (qx[k] - px[k]) * (y - py[k]) / (qy[k] - py[k] + 1e-300) + px[k])
        inside ^= cross
    return inside


def polygon_area(polygon: np.ndarray) -> float:
    x, y = polygon[:, 0], polygon[:, 1]
    return float(0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def distance_inside_polygon(x: np.ndarray, y: np.ndarray, polygon: np.ndarray) -> np.ndarray:
    """Distance of points to the nearest edge of the polygon (mm)."""
    best = np.full(len(x), np.inf)
    px, py = polygon[:, 0], polygon[:, 1]
    qx, qy = np.roll(px, -1), np.roll(py, -1)
    for k in range(len(px)):
        dx, dy = qx[k] - px[k], qy[k] - py[k]
        ll = dx * dx + dy * dy
        t = np.clip(((x - px[k]) * dx + (y - py[k]) * dy) / max(ll, 1e-300), 0, 1)
        best = np.minimum(best, np.hypot(x - px[k] - t * dx, y - py[k] - t * dy))
    return best
