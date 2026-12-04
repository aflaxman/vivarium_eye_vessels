"""One code for how thin vessels run relative to the radius behind the avascular zone, for a hand tracing and for a
network drawn like one.

    python ringdir.py trace            Giarratano's traced regions 1 to 30 that hold a zone (31 to 55 are never opened)
    python ringdir.py net PREFIX [...] networks, drawn at the pixel size and stroke of the tracings

Definition (the same for both). The picture is a binary drawing at 9.9 um per pixel. The zone is the largest part
of the background over 0.05 mm2. "Radial" at a place is the direction in which the distance from the zone grows
(the gradient of the distance map, smoothed over 30 um): for a zone that the cut of a region leaves open this needs
no centre. A thin vessel is a pixel of the skeleton of the drawing where the drawing is at most 3 pixels wide. Its
direction is the axis of the drawing there (structure tensor of the drawing smoothed over 15 um). cos^2 between the
two, averaged over the skeleton pixels in a band of distance from the zone: 1 is a spoke, 0 runs round, 0.5 no
order. Bands: 0 to 100 and 0 to 300 um (the ring itself is in them), and the same without the pixels that border
the zone (nearer than 15 um), and 15 to 60, 60 to 100, 100 to 200, 200 to 300 um.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

UM = 9.9
REGIONS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30)  # the development part, named one by one
BANDS = ((0, 100), (0, 300), (15, 100), (15, 300), (15, 60), (60, 100), (100, 200), (200, 300))
HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "data" / "giarratano_edinburgh" / "unpacked" / "segmented_images"


def measure(mask: np.ndarray, um: float = UM) -> dict | None:
    mask = mask.astype(bool)
    labels, count = ndi.label(~mask)
    if count == 0:
        return None
    sizes = ndi.sum(~mask, labels, np.arange(1, count + 1)) * um * um / 1e6
    k = int(np.argmax(sizes))
    if sizes[k] < 0.05:
        return None
    zone = labels == k + 1
    dist = ndi.distance_transform_edt(~zone) * um
    smooth = ndi.gaussian_filter(dist, 30.0 / um)
    gy, gx = np.gradient(smooth)
    gn = np.maximum(np.hypot(gx, gy), 1e-9)
    rx, ry = gx / gn, gy / gn
    f = ndi.gaussian_filter(mask.astype(float), 15.0 / um / 2.355 * 1.5)
    fy, fx = np.gradient(f)
    s = 20.0 / um
    jxx, jxy, jyy = ndi.gaussian_filter(fx * fx, s), ndi.gaussian_filter(fx * fy, s), ndi.gaussian_filter(fy * fy, s)
    # the axis of the drawing: across the main gradient
    theta = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    ax, ay = np.cos(theta), np.sin(theta)
    skel = skeletonize(mask)
    width = 2.0 * ndi.distance_transform_edt(mask)
    thin = skel & (width <= 3.0)
    cos2 = (ax * rx + ay * ry) ** 2
    out = {"zone_mm2_in_the_picture": float(sizes[k]), "zone_touches_the_edge": bool(zone[0].any() or zone[-1].any() or zone[:, 0].any() or zone[:, -1].any()),
           "thin_skeleton_pixels": int(thin.sum())}
    for lo, hi in BANDS:
        m = thin & (dist > lo) & (dist <= hi)
        out[f"cos2_{lo}_{hi}um"] = float(cos2[m].mean()) if m.sum() >= 20 else None
        out[f"n_{lo}_{hi}um"] = int(m.sum())
    return out


def draw(prefix: str, stroke_um: float = 16.0, half_mm: float = 1.3) -> np.ndarray:
    """A network as a tracing would show its superficial slab: drawn vessels, the bed of the nerve fibre layer and the
    superficial bed, as strokes of ``stroke_um`` (drawn vessels by their lumen if wider), at 9.9 um per pixel, about the fovea."""
    import pandas as pd

    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    use = seg["bed"].isin([0, 1]).to_numpy()
    a, b, r = seg["a"].to_numpy()[use], seg["b"].to_numpy()[use], seg["radius"].to_numpy()[use]
    n = int(round(2 * half_mm * 1e3 / UM))
    fine = 3  # drawn on a raster three times as fine, then counted down
    big = np.zeros((n * fine, n * fine), bool)
    px = UM / fine * 1e-3
    for t in np.linspace(0, 1, 5):
        sx, sy = x[a] * (1 - t) + x[b] * t, y[a] * (1 - t) + y[b] * t
        i, j = np.floor((sx + half_mm) / px).astype(int), np.floor((half_mm - sy) / px).astype(int)
        ok = (i >= 0) & (i < n * fine) & (j >= 0) & (j < n * fine)
        big[j[ok], i[ok]] = True
    wide = np.maximum(stroke_um, 2e3 * r)
    # strokes: one dilation for the capillary stroke; wider drawn vessels by their own width in classes
    out = ndi.binary_dilation(big, structure=disk(0.5e-3 * stroke_um / px))
    for lo in (20, 30, 45, 70):
        m = wide >= lo
        if not m.any():
            continue
        part = np.zeros_like(big)
        for t in np.linspace(0, 1, 5):
            sx, sy = x[a[m]] * (1 - t) + x[b[m]] * t, y[a[m]] * (1 - t) + y[b[m]] * t
            i, j = np.floor((sx + half_mm) / px).astype(int), np.floor((half_mm - sy) / px).astype(int)
            ok = (i >= 0) & (i < n * fine) & (j >= 0) & (j < n * fine)
            part[j[ok], i[ok]] = True
        out |= ndi.binary_dilation(part, structure=disk(0.5e-3 * lo / px))
    return out.reshape(n, fine, n, fine).mean(axis=(1, 3)) >= 0.5


def disk(radius_px: float) -> np.ndarray:
    k = int(np.ceil(radius_px))
    yy, xx = np.mgrid[-k : k + 1, -k : k + 1]
    return (xx * xx + yy * yy) <= radius_px * radius_px


def summary(rows: list[dict]) -> dict:
    out = {"pictures": len(rows)}
    for lo, hi in BANDS:
        key = f"cos2_{lo}_{hi}um"
        vals = np.array([r[key] for r in rows if r.get(key) is not None], float)
        w = np.array([r[f"n_{lo}_{hi}um"] for r in rows if r.get(key) is not None], float)
        if len(vals):
            out[key] = {"mean_over_pictures": round(float(vals.mean()), 3), "sd": round(float(vals.std()), 3), "pooled_over_pixels": round(float((vals * w).sum() / w.sum()), 3), "pictures": int(len(vals))}
    return out


if __name__ == "__main__":
    from PIL import Image

    if sys.argv[1] == "trace":
        rows, used = [], []
        for number in REGIONS:
            mask = np.array(Image.open(DATA / f"{number}.png")) > 0
            res = measure(mask)
            if res is not None:
                rows.append(res)
                used.append(number)
        print(json.dumps({"regions_with_a_zone": used, "per_region": rows, "summary": summary(rows)}, indent=1))
    else:
        rows = [measure(draw(prefix)) for prefix in sys.argv[2:]]
        print(json.dumps({"per_network": rows, "summary": summary([r for r in rows if r])}, indent=1))
