"""Measurements on an exported en face OCTA picture, written from definitions.

The same functions are applied to real exports and to renderings. A picture is a 2-D array of grey
levels (0 to 255), `um` its pixel size in micrometres, `valid` a mask of the pixels that belong to
the picture (the slab icon of AngioVue exports is taken out of both sides alike). Nothing here knows
whether a picture is real. Every function is tested on synthetic pictures with a known answer in
test_measures.py.

Definitions (lengths in um unless a name ends in _px):

plateau V            median grey of the cores of wide vessels. A wide vessel is a connected bright
                     structure (lightly smoothed picture above the level half way between the
                     picture's median and V) that survives an opening with a disc of diameter
                     WIDE_UM (at least 3.2 pixels) and whose skeleton is at least 250 um long; its
                     core are the pixels at least half that diameter inside it.
vessel mask          one fixed rule: picture smoothed with a Gaussian of 0.5 pixel, above 0.35 V,
                     specks of fewer than 4 pixels removed.
avascular zone       centre: the point of the central part of the picture that is farthest from the
                     vessel mask; inscribed radius R: that distance; area: the vessel-free region
                     round the centre that a disc of radius max(30 um, 0.3 R) can reach from it
                     (gaps in the bordering capillaries narrower than that disc do not let the zone
                     out); found only if 45 um < R < 600 um; inner disc (for the statistics of the
                     background): radius 0.6 R.
wide-vessel profile  mean of the grey profiles across a vessel over 100 um of its course.
ridge                centre line of a thin bright line: second derivative across it (Gaussian
                     derivative, sigma 1 pixel) below -RIDGE_CURVATURE V, local maximum across,
                     line-like, at least 60 um long, away from wide vessels, zone and border.
"""
from __future__ import annotations

from collections import deque

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

WIDE_UM = 35.0  # least apparent width of a wide vessel
WIDE_PX = 3.2  # and never fewer pixels than this
WIDE_LENGTH_UM = 250.0
MASK_LEVEL = 0.35  # of V: the fixed rule of the vessel mask
MASK_SMOOTH_PX = 0.5
ZONE_DISC_UM = 30.0
ZONE_DISC_SHARE = 0.3
ZONE_LARGEST_UM = 600.0
ZONE_INNER = 0.6
RIDGE_CURVATURE = 0.05  # of V per pixel^2
RIDGE_LENGTH_UM = 60.0
EIGHT = np.ones((3, 3), dtype=bool)


# ----------------------------------------------------------------------------- small tools


def robust_sd(x: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    return float(1.4826 * np.median(np.abs(x - np.median(x)))) if x.size else float("nan")


def open_disc(mask: np.ndarray, radius_px: float) -> tuple[np.ndarray, np.ndarray]:
    """Opening with a Euclidean disc: (opened mask, its core: pixels more than the radius inside)."""
    core = ndi.distance_transform_edt(mask) > radius_px
    if not core.any():
        return np.zeros_like(mask, dtype=bool), core
    return (ndi.distance_transform_edt(~core) <= radius_px) & mask, core


def skeleton_length_px(skeleton: np.ndarray) -> float:
    """Length of a one-pixel-wide skeleton: steps to the four neighbours count 1, diagonal steps
    sqrt 2, and a diagonal step is not counted where two straight steps already join the pixels."""
    s = np.asarray(skeleton, dtype=bool)
    straight = (s[:, :-1] & s[:, 1:]).sum() + (s[:-1, :] & s[1:, :]).sum()
    down_right = s[:-1, :-1] & s[1:, 1:] & ~s[:-1, 1:] & ~s[1:, :-1]
    down_left = s[:-1, 1:] & s[1:, :-1] & ~s[:-1, :-1] & ~s[1:, 1:]
    return float(straight + np.sqrt(2.0) * (down_right.sum() + down_left.sum()))


def trace_paths(skeleton: np.ndarray, least: int = 2) -> list[np.ndarray]:
    """The pieces of a skeleton between junctions and ends, each as an ordered (n, 2) array of
    (row, column). Two pixels are joined if they are neighbours along a row or a column, or
    diagonal neighbours that no pixel joins round the corner; a pixel joined to three or more
    others is a junction and is left out."""
    s = np.pad(np.asarray(skeleton, dtype=bool), 1)
    rows, cols = np.nonzero(s)
    n = len(rows)
    if n == 0:
        return []
    index = np.full(s.shape, -1, dtype=np.int64)
    index[rows, cols] = np.arange(n)
    table = np.full((n, 8), -1, dtype=np.int64)
    for k, (dr, dc) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        table[:, k] = index[rows + dr, cols + dc]
    for k, (dr, dc) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        round_the_corner = s[rows + dr, cols] | s[rows, cols + dc]
        table[:, 4 + k] = np.where(round_the_corner, -1, index[rows + dr, cols + dc])
    degree = (table >= 0).sum(axis=1)
    visited = degree >= 3
    joined = [row[row >= 0].tolist() for row in table]
    paths = []
    for start in np.nonzero(~visited)[0].tolist():
        if visited[start]:
            continue
        visited[start] = True
        path = deque([start])
        for forward in (True, False):
            here = start
            while True:
                step = [q for q in joined[here] if not visited[q]]
                if not step:
                    break
                here = step[0]
                visited[here] = True
                if forward:
                    path.append(here)
                else:
                    path.appendleft(here)
        if len(path) >= least:
            order = np.fromiter(path, dtype=np.int64)
            paths.append(np.stack([rows[order] - 1, cols[order] - 1], axis=1))
    return paths


def sample_profiles(img: np.ndarray, rows: np.ndarray, cols: np.ndarray, nr: np.ndarray, nc: np.ndarray, offsets_px: np.ndarray) -> np.ndarray:
    """Grey along straight lines through (rows, cols) in direction (nr, nc): array (points, offsets),
    bilinear."""
    rr = rows[:, None] + nr[:, None] * offsets_px[None, :]
    cc = cols[:, None] + nc[:, None] * offsets_px[None, :]
    return ndi.map_coordinates(img, [rr, cc], order=1, mode="nearest")


def hessian(img: np.ndarray, sigma: float) -> dict:
    """Gaussian derivatives; eigenvalues (low <= high) and the unit vector across a bright line
    (the direction of the low eigenvalue), as (row, column) components."""
    hrr = ndi.gaussian_filter(img, sigma, order=(2, 0))
    hcc = ndi.gaussian_filter(img, sigma, order=(0, 2))
    hrc = ndi.gaussian_filter(img, sigma, order=(1, 1))
    half = 0.5 * (hcc + hrr)
    root = np.sqrt((0.5 * (hcc - hrr)) ** 2 + hrc**2)
    theta = 0.5 * np.arctan2(2.0 * hrc, hcc - hrr)  # direction (column, row) = (cos, sin) of the high eigenvalue
    return {"low": half - root, "high": half + root, "across_r": np.cos(theta), "across_c": -np.sin(theta)}


MO_FACTOR = 8  # Mo 2016 read pictures of about 1.3 um per pixel: an export upsampled about 8 times


def upsample_bicubic(img: np.ndarray, factor: int = MO_FACTOR) -> np.ndarray:
    """The picture as an export program enlarges it (bicubic, Pillow). Fine pixel i has its centre at
    coarse coordinate (i + 0.5) / factor - 0.5."""
    from PIL import Image

    h, w = img.shape
    return np.asarray(Image.fromarray(img.astype(np.float32), mode="F").resize((w * factor, h * factor), Image.BICUBIC), dtype=np.float32)


def steepest_width(profile: np.ndarray, t: np.ndarray, reach: float | None = None) -> float:
    """The rule of Mo 2016: distance between the peak and the trough of the derivative of a mean
    cross-section (looked for within `reach` of its maximum near t = 0), in the units of t."""
    step = float(t[1] - t[0])
    top = int(np.argmin(np.abs(t)))  # the cross-section is centred: the rise is looked for before t = 0, the fall after
    slope = np.gradient(profile, t)
    lo = 0 if reach is None else max(0, top - int(round(reach / step)))
    hi = len(t) - 1 if reach is None else min(len(t) - 1, top + int(round(reach / step)))
    if top - lo < 2 or hi - top < 2:
        return float("nan")
    rise = int(lo + np.argmax(slope[lo : top + 1]))
    fall = int(top + np.argmin(slope[top : hi + 1]))
    return float(t[fall] + extremum_offset(slope, fall) * step - t[rise] - extremum_offset(slope, rise) * step)


def extremum_offset(values: np.ndarray, index: int) -> float:
    """Place of an extremum between samples, in samples from `index` (parabola through three)."""
    if index <= 0 or index >= len(values) - 1:
        return 0.0
    a, b, c = values[index - 1], values[index], values[index + 1]
    bend = a - 2.0 * b + c
    return float(np.clip(0.5 * (a - c) / bend, -0.5, 0.5)) if bend != 0 else 0.0


def crossing(profile: np.ndarray, t: np.ndarray, start: int, step: int, level: float) -> float:
    """Position where the profile first falls below `level`, walking from index start in direction
    step (linear interpolation); NaN if it never does."""
    i = start
    n = len(profile)
    while 0 <= i + step < n:
        j = i + step
        if profile[j] < level <= profile[i]:
            f = (profile[i] - level) / max(profile[i] - profile[j], 1e-9)
            return float(t[i] + f * (t[j] - t[i]))
        i = j
    return float("nan")


# ----------------------------------------------------------------------------- plateau, mask, zone


def wide_vessels(img: np.ndarray, um: float, valid: np.ndarray) -> dict | None:
    """Wide vessels and the plateau V (see the definitions at the top). None if the picture has none."""
    smooth = ndi.gaussian_filter(img.astype(float), 0.7)
    wide_um = max(WIDE_UM, WIDE_PX * um)
    radius = 0.5 * wide_um / um
    v = float(np.percentile(smooth[valid], 99.5))
    middle = float(np.median(img[valid]))
    found = None
    for _ in range(4):
        mask = (smooth > middle + 0.5 * (v - middle)) & valid
        opened, core = open_disc(mask, radius)
        if not opened.any() or opened.sum() > 0.3 * valid.sum():
            break
        skeleton = skeletonize(opened)
        labels, count = ndi.label(opened, structure=EIGHT)
        length = ndi.sum(skeleton, labels, index=np.arange(1, count + 1)) * um
        keep = np.r_[False, length >= WIDE_LENGTH_UM][labels]
        core &= keep
        if core.sum() < 20:
            break
        new = float(np.median(img[core]))
        found = {"V": new, "mask": opened & keep, "core": core, "skeleton": skeleton & keep, "radius_px": radius, "wide_um": wide_um, "inside_px": ndi.distance_transform_edt(mask)}
        if abs(new - v) <= 0.01 * v:
            break
        v = new
    return found


def vessel_mask(img: np.ndarray, valid: np.ndarray, v: float) -> np.ndarray:
    mask = (ndi.gaussian_filter(img.astype(float), MASK_SMOOTH_PX) > MASK_LEVEL * v) & valid
    labels, count = ndi.label(mask, structure=EIGHT)
    if count:
        size = ndi.sum(mask, labels, index=np.arange(1, count + 1))
        mask &= np.r_[False, size >= 4][labels]
    return mask


def avascular_zone(mask: np.ndarray, um: float, valid: np.ndarray, central: float = 0.3) -> dict:
    """Zone by the fixed rule (see top). `central`: the centre is looked for within this share of
    the picture's side on each side of its middle."""
    free = np.pad(~mask & valid, 1)
    distance = ndi.distance_transform_edt(free)[1:-1, 1:-1]
    h, w = mask.shape
    window = np.zeros_like(mask, dtype=bool)
    window[int(h * (0.5 - central)) : int(h * (0.5 + central)), int(w * (0.5 - central)) : int(w * (0.5 + central))] = True
    inside = np.where(window, distance, -1.0)
    row, col = np.unravel_index(int(np.argmax(inside)), inside.shape)
    radius_px = float(distance[row, col])
    disc_px = max(ZONE_DISC_UM / um, ZONE_DISC_SHARE * radius_px)
    out = {"row": int(row), "col": int(col), "inscribed_radius_um": radius_px * um, "ok": bool(1.5 * ZONE_DISC_UM < radius_px * um < ZONE_LARGEST_UM)}
    rr, cc = np.indices(mask.shape)
    out["inner"] = (np.hypot(rr - row, cc - col) <= ZONE_INNER * radius_px) & valid
    if out["ok"]:
        reach = distance > disc_px
        labels, _ = ndi.label(reach, structure=EIGHT)
        seed = labels[row, col]
        region = (ndi.distance_transform_edt(labels != seed) <= disc_px) & free[1:-1, 1:-1]
        out["region"] = region
        out["area_mm2"] = float(region.sum() * um * um * 1e-6)
    else:
        out["region"] = np.zeros_like(mask, dtype=bool)
        out["area_mm2"] = float("nan")
    return out


def density_measures(mask: np.ndarray, um: float, valid: np.ndarray, zone: dict | None) -> dict:
    """Item 7: area density, skeleton length per area, distance of background pixels to the mask."""
    area_mm2 = valid.sum() * um * um * 1e-6
    skeleton = skeletonize(mask)
    distance = ndi.distance_transform_edt(~mask) * um
    background = valid & ~mask
    if zone is not None and zone["ok"]:
        background &= ~ndi.binary_dilation(zone["region"], iterations=max(1, int(round(20.0 / um))))
    d = distance[background]
    return {
        "density": float(mask.sum() / valid.sum()),
        "skeleton_mm_per_mm2": float(skeleton_length_px(skeleton & valid) * um * 1e-3 / area_mm2),
        "gap_distance_mean_um": float(d.mean()) if d.size else float("nan"),
        "gap_distance_median_um": float(np.median(d)) if d.size else float("nan"),
        "gap_distance_p90_um": float(np.percentile(d, 90)) if d.size else float("nan"),
    }


# ----------------------------------------------------------------------------- item 1: grey levels


def grey_levels(img: np.ndarray, valid: np.ndarray, v: float) -> dict:
    g = img[valid]
    out = {f"p{q:02d}": float(np.percentile(g, q)) for q in (1, 5, 10, 25, 50, 75, 90, 95, 99)}
    out.update({"mean": float(g.mean()), "sd": float(g.std()), "black_share": float(np.mean(g <= 0)), "saturated_share": float(np.mean(g >= 255)), "levels_used": int(len(np.unique(np.round(g))))})
    if np.isfinite(v) and v > 0:
        out.update({f"p{q:02d}_rel": out[f"p{q:02d}"] / v for q in (5, 25, 50, 75, 95)})
        out["mean_rel"] = out["mean"] / v
    return out


def zone_levels(img: np.ndarray, inner: np.ndarray, v: float) -> dict:
    g = img[inner]
    if g.size < 30:
        return {}
    sd = float(g.std())
    out = {"zone_pixels": int(g.size), "zone_mean": float(g.mean()), "zone_sd": sd, "zone_black_share": float(np.mean(g <= 0)), "zone_median": float(np.median(g)), "zone_p95": float(np.percentile(g, 95))}
    out["zone_skewness"] = float(np.mean((g - g.mean()) ** 3) / sd**3) if sd > 0 else float("nan")
    if np.isfinite(v) and v > 0:
        out.update({"zone_mean_rel": out["zone_mean"] / v, "zone_sd_rel": sd / v, "zone_p95_rel": out["zone_p95"] / v})
    return out


# ----------------------------------------------------------------------------- item 2: wide vessels


def profile_measures(profile: np.ndarray, t_um: np.ndarray) -> dict:
    """Width at half height, 10 to 90 % edge width and plateau of a mean profile across a wide
    vessel whose centre is near t = 0. Each side has its own baseline: the median of the profile
    25 to 60 um outside its half-height point (first pass with the lowest tenth as baseline)."""
    n = len(profile)
    centre = int(np.argmin(np.abs(t_um)))
    step_um = float(t_um[1] - t_um[0])
    top = float(np.max(profile[max(centre - 2, 0) : centre + 3]))
    low = float(np.percentile(profile, 10))
    sides = {}
    for name, step in (("left", -1), ("right", 1)):
        half = crossing(profile, t_um, centre, step, 0.5 * (top + low))
        if not np.isfinite(half):
            return {}
        outer = (t_um * step >= abs(half) + 25.0) & (t_um * step <= abs(half) + 60.0)
        if outer.sum() < 3:
            return {}
        sides[name] = {"half": half, "base": float(np.median(profile[outer]))}
    width0 = sides["right"]["half"] - sides["left"]["half"]
    inner = np.abs(t_um - 0.5 * (sides["right"]["half"] + sides["left"]["half"])) <= max(0.15 * width0, 0.75 * step_um)
    plateau = float(profile[inner].mean())
    out = {"plateau": plateau}
    edges, halves = [], []
    for name, step in (("left", -1), ("right", 1)):
        base = sides[name]["base"]
        if plateau - base <= 0:
            return {}
        start = int(np.argmin(np.abs(t_um - 0.5 * (sides["right"]["half"] + sides["left"]["half"]))))
        t90 = crossing(profile, t_um, start, step, base + 0.9 * (plateau - base))
        t50 = crossing(profile, t_um, start, step, base + 0.5 * (plateau - base))
        t10 = crossing(profile, t_um, start, step, base + 0.1 * (plateau - base))
        halves.append(t50)
        edges.append(abs(t10 - t90))
        out[f"base_{name}"] = base
    out["fwhm_um"] = float(halves[1] - halves[0])
    out["edge_10_90_um"] = float(np.nanmean(edges)) if np.isfinite(edges).any() else float("nan")
    out["edge_sides_measured"] = int(np.isfinite(edges).sum())
    return out


def series_grain(values: np.ndarray) -> dict:
    """Coefficient of variation and autocorrelation (lags 1 to 3) of a series after a straight
    line is taken off."""
    x = np.arange(len(values), dtype=float)
    rest = values - np.polyval(np.polyfit(x, values, 1), x)
    var = float(np.mean(rest**2))
    out = {"cv": float(np.sqrt(var) / max(values.mean(), 1e-9))}
    for lag in (1, 2, 3):
        out[f"r{lag}"] = float(np.mean(rest[:-lag] * rest[lag:]) / var) if var > 0 and len(rest) > lag + 2 else float("nan")
    return out


def wide_vessel_measures(img: np.ndarray, um: float, valid: np.ndarray, wide: dict) -> dict:
    """Item 2. Mean profiles over 100 um pieces of the centre lines of wide vessels; grain of the
    grey along the centre line over pieces of 240 um (at least 16 pixels)."""
    img = img.astype(float)
    hess = hessian(img, max(2.0, wide["radius_px"]))
    step_px = 0.25
    reach_px = 200.0 / um
    offsets = np.arange(-reach_px, reach_px + 1e-6, step_px)
    t_um = offsets * um
    piece = max(6, int(round(100.0 / um)))
    grain_piece = max(16, int(round(240.0 / um)))
    h, w = img.shape
    border = max(4, int(round(40.0 / um)))
    results, grains = [], []
    fine = upsample_bicubic(img)
    for path in trace_paths(wide["skeleton"], least=piece):
        rows, cols = path[:, 0], path[:, 1]
        ok = (rows >= border) & (rows < h - border) & (cols >= border) & (cols < w - border) & valid[rows, cols]
        inside = wide["inside_px"][rows, cols]
        ok &= inside > wide["radius_px"]
        ok[:3] = False  # the ends of a piece touch junctions
        ok[-3:] = False
        index = np.nonzero(ok)[0]
        if len(index) < piece:
            continue
        runs = np.split(index, np.nonzero(np.diff(index) > 1)[0] + 1)
        for run in runs:
            for start in range(0, len(run) - piece + 1, piece):
                part = run[start : start + piece]
                r, c = rows[part].astype(float), cols[part].astype(float)
                nr, nc = hess["across_r"][rows[part], cols[part]], hess["across_c"][rows[part], cols[part]]
                # the same sense for every profile of a piece
                flip = np.sign(nr * nr[0] + nc * nc[0])
                profiles = sample_profiles(img, r, c, nr * flip, nc * flip, offsets)
                # centre every profile on the middle of its part above half its own height
                aligned = []
                for p in profiles:
                    mid = len(p) // 2
                    level = 0.5 * (p[max(mid - 2, 0) : mid + 3].max() + np.percentile(p, 10))
                    left, right = crossing(p, offsets, mid, -1, level), crossing(p, offsets, mid, 1, level)
                    if not (np.isfinite(left) and np.isfinite(right)):
                        continue
                    aligned.append(np.interp(offsets + 0.5 * (left + right), offsets, p))
                if len(aligned) < piece - 2:
                    continue
                m = profile_measures(np.mean(aligned, axis=0), t_um)
                if m and np.isfinite(m["fwhm_um"]) and m["fwhm_um"] >= wide["wide_um"]:
                    # the same piece as Mo 2016 read it: enlarged picture, peak and trough of the derivative
                    cross = sample_profiles(fine, (r + 0.5) * MO_FACTOR - 0.5, (c + 0.5) * MO_FACTOR - 0.5, nr * flip, nc * flip, offsets * MO_FACTOR)
                    centred = []
                    for p in cross:
                        mid = len(p) // 2
                        level = 0.5 * (p[max(mid - 2, 0) : mid + 3].max() + np.percentile(p, 10))
                        left, right = crossing(p, offsets, mid, -1, level), crossing(p, offsets, mid, 1, level)
                        if np.isfinite(left) and np.isfinite(right):
                            centred.append(np.interp(offsets + 0.5 * (left + right), offsets, p))
                    if len(centred) >= piece - 2:
                        mean_cross = ndi.gaussian_filter1d(np.mean(centred, axis=0), 1.0)
                        m["mo_width_um"] = steepest_width(mean_cross, offsets, reach=(0.5 * m["fwhm_um"] + 25.0) / um) * um
                    m["row"], m["col"] = float(r[len(r) // 2]), float(c[len(c) // 2])
                    results.append(m)
            if len(run) >= grain_piece:
                keep = run[inside[run] > wide["radius_px"] + 0.5] if (inside[run] > wide["radius_px"] + 0.5).sum() >= grain_piece else run
                for start in range(0, len(keep) - grain_piece + 1, grain_piece):
                    part = keep[start : start + grain_piece]
                    if np.all(np.diff(part) == 1):
                        grains.append(series_grain(img[rows[part], cols[part]]))
    out = {"wide_pieces": len(results), "wide_grain_pieces": len(grains)}
    if results:
        for key in ("fwhm_um", "edge_10_90_um", "plateau"):
            values = np.array([m[key] for m in results], dtype=float)
            values = values[np.isfinite(values)]
            if values.size:
                out[f"wide_{key}"] = float(np.median(values))
        out["wide_fwhm_p10_um"] = float(np.percentile([m["fwhm_um"] for m in results], 10))
        out["wide_base"] = float(np.median([0.5 * (m["base_left"] + m["base_right"]) for m in results]))
        mo = np.array([m.get("mo_width_um", np.nan) for m in results], dtype=float)
        if np.isfinite(mo).any():
            out["wide_mo_minus_fwhm_um"] = float(np.nanmedian(mo - np.array([m["fwhm_um"] for m in results])))
    out["_wide_detail"] = results
    if grains:
        for key in ("cv", "r1", "r2", "r3"):
            values = np.array([g[key] for g in grains], dtype=float)
            out[f"wide_grain_{key}"] = float(np.nanmedian(values))
    return out


# ----------------------------------------------------------------------------- item 3: thin vessels


def ridge_map(img: np.ndarray, valid: np.ndarray, v: float, exclude: np.ndarray, hess: dict | None = None) -> tuple[np.ndarray, dict]:
    img = img.astype(float)
    hess = hessian(img, 1.0) if hess is None else hess
    smooth = ndi.gaussian_filter(img, 1.0)
    rr, cc = np.indices(img.shape, dtype=float)
    ahead = ndi.map_coordinates(smooth, [rr + hess["across_r"], cc + hess["across_c"]], order=1, mode="nearest")
    behind = ndi.map_coordinates(smooth, [rr - hess["across_r"], cc - hess["across_c"]], order=1, mode="nearest")
    ridge = (hess["low"] < -RIDGE_CURVATURE * v) & (np.abs(hess["high"]) < 0.5 * np.abs(hess["low"])) & (smooth >= ahead) & (smooth >= behind)
    ridge &= valid & ~exclude
    return skeletonize(ridge), hess


def line_profile_measures(profile: np.ndarray, t_px: np.ndarray, um: float) -> dict:
    """A mean profile across a thin line centred near t = 0: peak, the minima of the gaps on both
    sides (within 60 um), width at half height between peak and gap (each side its own gap), and
    the width between the steepest points (the rule of Mo 2016)."""
    centre = int(np.argmin(np.abs(t_px)))
    near = np.abs(t_px) <= 0.75
    peak_index = int(np.nonzero(near)[0][np.argmax(profile[near])])
    peak = float(profile[peak_index])
    reach = min(60.0 / um, float(t_px[-1]))
    left = (t_px < t_px[peak_index] - 0.99) & (t_px >= t_px[peak_index] - reach)
    right = (t_px > t_px[peak_index] + 0.99) & (t_px <= t_px[peak_index] + reach)
    if left.sum() < 2 or right.sum() < 2:
        return {}
    li = int(np.nonzero(left)[0][np.argmin(profile[left])])
    ri = int(np.nonzero(right)[0][np.argmin(profile[right])])
    gap_left, gap_right = float(profile[li]), float(profile[ri])
    if peak <= max(gap_left, gap_right):
        return {}
    half_left = crossing(profile, t_px, peak_index, -1, 0.5 * (peak + gap_left))
    half_right = crossing(profile, t_px, peak_index, 1, 0.5 * (peak + gap_right))
    slope = np.gradient(ndi.uniform_filter1d(profile, 3), t_px)
    rise = int(li + np.argmax(slope[li : peak_index + 1]))
    fall = int(peak_index + np.argmin(slope[peak_index : ri + 1]))
    steepest = t_px[fall] + extremum_offset(slope, fall) * (t_px[1] - t_px[0]) - t_px[rise] - extremum_offset(slope, rise) * (t_px[1] - t_px[0])
    gap = 0.5 * (gap_left + gap_right)
    return {
        "peak": peak,
        "gap": gap,
        "fwhm_um": float((half_right - half_left) * um),
        "derivative_um": float(steepest * um),
        "contrast": float((peak - gap) / peak),
        "gap_reach_um": float(0.5 * (t_px[ri] - t_px[li]) * um),
    }


def thin_vessel_measures(img: np.ndarray, um: float, valid: np.ndarray, v: float, exclude: np.ndarray) -> dict:
    """Item 3. Ridges of thin vessels: brightness on the ridge, width, contrast with the gap beside
    it, and how the grey varies along the course (beading)."""
    img = img.astype(float)
    ridge, hess = ridge_map(img, valid, v, exclude)
    least = max(5, int(round(RIDGE_LENGTH_UM / um)))
    paths = trace_paths(ridge, least=least)
    offsets = np.arange(-6.0, 6.0 + 1e-6, 0.25)
    grow, gcol = ndi.gaussian_filter(img, 1.0, order=(1, 0)), ndi.gaussian_filter(img, 1.0, order=(0, 1))
    area_mm2 = float((valid & ~exclude).sum() * um * um * 1e-6)
    fine = upsample_bicubic(img)
    fine_offsets = np.arange(-4.0, 4.0 + 1e-6, 1.0 / MO_FACTOR)
    mo_widths = []
    detail = []
    bright, widths, derivs, contrasts, gaps, cvs, r1s, lengths = [], [], [], [], [], [], [], []
    for path in paths:
        rows, cols = path[:, 0], path[:, 1]
        values = img[rows, cols]
        bright.append(float(values.mean()))
        lengths.append(len(path))
        if len(path) >= max(8, least):
            g = series_grain(values)
            cvs.append(g["cv"])
            r1s.append(g["r1"])
        nr, nc = hess["across_r"][rows, cols], hess["across_c"][rows, cols]
        # sub-pixel place of the ridge across the line: where the first derivative across it vanishes
        first = grow[rows, cols] * nr + gcol[rows, cols] * nc
        shift = np.clip(-first / np.minimum(hess["low"][rows, cols], -1e-9), -0.5, 0.5)
        flip = np.sign(nr * nr[0] + nc * nc[0])
        flip[flip == 0] = 1.0
        profiles = sample_profiles(img, rows + shift * nr, cols + shift * nc, nr * flip, nc * flip, offsets)
        m = line_profile_measures(profiles.mean(axis=0), offsets, um)
        if m and np.isfinite(m["fwhm_um"]):
            widths.append(m["fwhm_um"])
            derivs.append(m["derivative_um"])
            contrasts.append(m["contrast"])
            gaps.append(m["gap"])
            # the same cross-section as Mo 2016 read it: on the enlarged picture, peak and trough of the derivative
            fr, fc = (rows + shift * nr + 0.5) * MO_FACTOR - 0.5, (cols + shift * nc + 0.5) * MO_FACTOR - 0.5
            cross = sample_profiles(fine, fr, fc, nr * flip, nc * flip, fine_offsets * MO_FACTOR).mean(axis=0)
            mo = steepest_width(cross, fine_offsets, reach=m["gap_reach_um"] / um) * um
            if np.isfinite(mo):
                mo_widths.append(mo)
            middle = len(path) // 2
            detail.append({"row": float(rows[middle]), "col": float(cols[middle]), "length_px": len(path), "brightness": float(values.mean()), "fwhm_um": m["fwhm_um"], "derivative_um": m["derivative_um"], "mo_width_um": mo, "contrast": m["contrast"]})
    out = {"ridges": len(paths), "ridge_mm_per_mm2": float(sum(lengths) * um * 1e-3 / area_mm2) if area_mm2 > 0 else float("nan")}
    if len(bright) >= 5:
        b = np.array(bright) / v
        out.update({"ridge_brightness_rel": float(np.median(b)), "ridge_brightness_p10_rel": float(np.percentile(b, 10)), "ridge_brightness_p90_rel": float(np.percentile(b, 90)), "ridge_brightness_grey": float(np.median(bright))})
    if len(widths) >= 5:
        out.update({
            "ridge_fwhm_um": float(np.median(widths)), "ridge_fwhm_p10_um": float(np.percentile(widths, 10)),
            "ridge_derivative_um": float(np.median(derivs)), "ridge_contrast": float(np.median(contrasts)),
            "ridge_gap_rel": float(np.median(gaps) / v),
        })  # fmt: skip
    if len(mo_widths) >= 5:
        out.update({"ridge_mo_width_um": float(np.median(mo_widths)), "ridge_mo_width_p05_um": float(np.percentile(mo_widths, 5)), "ridge_mo_width_min_um": float(np.min(mo_widths)), "ridge_mo_width_sd_um": float(np.std(mo_widths))})
    if len(cvs) >= 5:
        out.update({"ridge_beading_cv": float(np.median(cvs)), "ridge_beading_r1": float(np.nanmedian(r1s))})
    out["_ridge_detail"] = detail
    return out


# ----------------------------------------------------------------------------- item 4: texture


def autocorrelation(img: np.ndarray, region: np.ndarray, lags=(1, 2, 3)) -> dict:
    """Autocorrelation of the grey inside `region` along rows (shift along x) and along columns
    (shift along y); mean and variance are those of the region."""
    g = img.astype(float)
    inside = g[region]
    if inside.size < 50 or inside.std() == 0:
        return {}
    mean, var = inside.mean(), inside.var()
    d = np.where(region, g - mean, 0.0)
    out = {}
    for lag in lags:
        both = region[:, :-lag] & region[:, lag:]
        out[f"x{lag}"] = float((d[:, :-lag] * d[:, lag:])[both].mean() / var) if both.sum() > 30 else float("nan")
        both = region[:-lag, :] & region[lag:, :]
        out[f"y{lag}"] = float((d[:-lag, :] * d[lag:, :])[both].mean() / var) if both.sum() > 30 else float("nan")
    return out


SPECTRUM_EDGES = (0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.5, 15.0, 20.0, 25.0, 30.0, 40.0, 60.0)  # cycles per mm


def power_spectrum(img: np.ndarray, um: float, valid: np.ndarray) -> dict:
    """Radial power spectrum of the picture (pixels outside `valid` set to the median; mean taken
    off; Hann window): share of the power in rings of spatial frequency, and the power at high
    frequency across rows over that along rows (line structure along the fast axis raises it)."""
    g = img.astype(float).copy()
    g[~valid] = np.median(g[valid])
    g -= g.mean()
    h, w = g.shape
    g *= np.hanning(h)[:, None] * np.hanning(w)[None, :]
    power = np.abs(np.fft.fft2(g)) ** 2
    fy = np.fft.fftfreq(h, d=um * 1e-3)[:, None]
    fx = np.fft.fftfreq(w, d=um * 1e-3)[None, :]
    radius = np.hypot(fx, fy)
    nyquist = 0.5 / (um * 1e-3)
    power[0, 0] = 0.0
    total = power[radius <= nyquist].sum()
    out = {}
    for lo, hi in zip(SPECTRUM_EDGES[:-1], SPECTRUM_EDGES[1:]):
        if lo >= nyquist:
            break
        out[f"band_{lo:g}_{hi:g}"] = float(power[(radius >= lo) & (radius < min(hi, nyquist + 1e-9))].sum() / total)
    out["centroid_cyc_per_mm"] = float((power * radius)[radius <= nyquist].sum() / total)
    across_rows = power[(np.abs(fy) > 0.5 * nyquist) & (np.abs(fx) < 0.25 * nyquist)].sum()
    along_rows = power[(np.abs(fx) > 0.5 * nyquist) & (np.abs(fy) < 0.25 * nyquist)].sum()
    out["rows_over_columns_high"] = float(across_rows / along_rows) if along_rows > 0 else float("nan")
    return out


def line_variance_share(img: np.ndarray, valid: np.ndarray) -> dict:
    """Share of the variance of the picture that sits in whole rows (and whole columns): the
    variance of the row means, after their running median over 9 rows is taken off, over the
    variance of all pixels."""
    g = np.where(valid, img.astype(float), np.nan)
    total = np.nanvar(g)
    out = {}
    for name, axis in (("rows", 1), ("cols", 0)):
        means = np.nanmean(g, axis=axis)
        rest = means - ndi.median_filter(means, size=9, mode="nearest")
        out[f"{name}_variance_share"] = float(np.var(rest) / total) if total > 0 else float("nan")
    return out


# ----------------------------------------------------------------------------- item 5: two slabs


def slab_relation(sup: np.ndarray, deep: np.ndarray, um: float, valid: np.ndarray, wide: dict | None, zone: dict | None) -> dict:
    """Correlation of the deeper slab with the superficial one outside the avascular zone, and the
    copy of wide superficial vessels in the deeper slab: (deep on the vessel - deep beside it) /
    (superficial on the vessel - superficial beside it). 'On': the cores of the wide vessels of the
    superficial picture; 'beside': pixels 40 to 100 um from their outline."""
    sup, deep = sup.astype(float), deep.astype(float)
    region = valid.copy()
    if zone is not None and zone["ok"]:
        rr, cc = np.indices(sup.shape)
        region &= np.hypot(rr - zone["row"], cc - zone["col"]) > 1.3 * zone["inscribed_radius_um"] / um
    out = {}
    if region.sum() > 100:
        a, b = sup[region], deep[region]
        out["correlation"] = float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")
    if wide is not None:
        distance = ndi.distance_transform_edt(~wide["mask"]) * um
        beside = (distance >= 40.0) & (distance <= 100.0) & valid
        on = wide["core"] & valid
        if on.sum() >= 20 and beside.sum() >= 50:
            own = sup[on].mean() - sup[beside].mean()
            out["copy_of_wide_vessels"] = float((deep[on].mean() - deep[beside].mean()) / own) if own > 0 else float("nan")
            out["deep_on_wide"] = float(deep[on].mean())
            out["deep_beside_wide"] = float(deep[beside].mean())
            out["copy_pixels"] = int(on.sum())
    return out


# ----------------------------------------------------------------------------- item 6: motion lines


def line_events(img: np.ndarray, valid: np.ndarray, v: float, axis: int = 0) -> dict:
    """Lines along the fast axis that eye motion leaves. axis 0: lines are rows; 1: columns.

    For every line: e = mean, over the pixels of the line, of (grey - median of the same pixel
    in the two lines before and the two after), and f = the share of its pixels above that median.
    bright line: e above both 5 robust SD of e over the picture and 0.03 V, with f above 0.65;
    dark line: the mirror image. break (the scan is displaced from one line to the next): the
    correlation of a line with the next falls below the running median of that correlation (13
    lines) by more than 6 robust SD and by more than 0.15, and the pairs before and after it do
    not share at least half of the fall. Lines next to each other count as one event."""
    g = img.astype(float) if axis == 0 else img.astype(float).T
    ok = valid if axis == 0 else valid.T
    g = np.where(ok, g, np.nan)
    n = g.shape[0]
    excess, share, corr = np.full(n, np.nan), np.full(n, np.nan), np.full(n - 1, np.nan)
    filled = np.where(np.isfinite(g), g, np.nanmedian(g))
    for i in range(2, n - 2):
        around = np.where(np.isfinite(g[[i - 2, i - 1, i + 1, i + 2]]).all(axis=0), np.median(filled[[i - 2, i - 1, i + 1, i + 2]], axis=0), np.nan)
        d = g[i] - around
        good = np.isfinite(d)
        if good.sum() > 0.5 * g.shape[1]:
            excess[i] = d[good].mean()
            share[i] = float(np.mean(d[good] > 0))
    for i in range(n - 1):
        good = np.isfinite(g[i]) & np.isfinite(g[i + 1])
        if good.sum() > 0.5 * g.shape[1] and g[i][good].std() > 0 and g[i + 1][good].std() > 0:
            corr[i] = np.corrcoef(g[i][good], g[i + 1][good])[0, 1]
    spread = robust_sd(excess[np.isfinite(excess)])
    level = max(5.0 * spread, 0.03 * v)
    bright = np.nan_to_num(excess, nan=0.0) > level
    bright &= np.nan_to_num(share, nan=0.5) > 0.65
    dark = np.nan_to_num(excess, nan=0.0) < -level
    dark &= np.nan_to_num(share, nan=0.5) < 0.35
    c = corr[np.isfinite(corr)]
    filled = np.nan_to_num(corr, nan=float(np.nanmedian(c)) if c.size else 0.0)
    base = ndi.median_filter(filled, size=13, mode="nearest")
    drop = base - filled
    limit = max(6.0 * robust_sd(drop), 0.15)
    before = np.r_[filled[0], filled[:-1]] - filled
    after = np.r_[filled[1:], filled[-1]] - filled
    breaks = (drop > limit) & (before > 0.5 * drop) & (after > 0.5 * drop)
    line = bright | dark
    near_line = ndi.binary_dilation(line, iterations=1)
    lone_break = breaks & ~near_line[:-1] & ~near_line[1:]

    def events(flags: np.ndarray) -> int:
        return int(ndi.label(flags)[1])

    return {
        "bright": events(bright), "dark": events(dark), "breaks": events(lone_break),
        "events": events(bright | dark) + events(lone_break),
        "bright_lines": np.nonzero(bright)[0].tolist(), "dark_lines": np.nonzero(dark)[0].tolist(), "break_lines": np.nonzero(lone_break)[0].tolist(),
        "excess_of_bright_rel": float(np.median(excess[bright]) / v) if bright.any() else float("nan"),
        "neighbour_correlation_median": float(np.nanmedian(c)) if c.size else float("nan"),
        "lines_below_0p4": int(np.sum(c < 0.4)),
    }  # fmt: skip


# ----------------------------------------------------------------------------- one picture


def measure_picture(img: np.ndarray, um: float, valid: np.ndarray | None = None, reference: dict | None = None, region_only: bool = False) -> dict:
    """Everything that one picture gives. reference: results of the superficial picture of the same
    scan (its V and zone are used for deeper slabs, whose own wide vessels are not their own).
    region_only: a small cut-out without zone and without wide vessels (V := 99.5th percentile)."""
    img = np.asarray(img, dtype=float)
    valid = np.ones(img.shape, dtype=bool) if valid is None else valid
    out: dict = {"um": um, "pixels": int(img.shape[0])}
    aux: dict = {}
    wide = None if region_only else wide_vessels(img, um, valid)
    own_v = wide["V"] if wide is not None else float("nan")
    out["V_own"] = own_v
    out["wide_core_pixels"] = int(wide["core"].sum()) if wide is not None else 0
    if reference is not None:
        v = reference["V"]
    elif region_only or wide is None:
        v = float(np.percentile(ndi.gaussian_filter(img, 0.7)[valid], 99.5))
    else:
        v = own_v
    out["V"] = v
    mask = vessel_mask(img, valid, v)
    if region_only:
        zone = None
    else:
        zone = avascular_zone(mask, um, valid)
        out.update({"zone_inscribed_radius_um": zone["inscribed_radius_um"], "zone_area_mm2": zone["area_mm2"], "zone_ok": zone["ok"], "zone_row": zone["row"], "zone_col": zone["col"]})
    out.update({"grey_" + k: val for k, val in grey_levels(img, valid, v).items()})
    stats_zone = reference["zone"] if reference is not None and reference.get("zone") is not None else zone
    if stats_zone is not None and stats_zone["ok"]:
        out.update(zone_levels(img, stats_zone["inner"], v))
        for k, val in autocorrelation(img, stats_zone["inner"]).items():
            out[f"zone_acf_{k}"] = val
    for k, val in autocorrelation(img, valid).items():
        out[f"acf_{k}"] = val
    out.update({"spectrum_" + k: val for k, val in power_spectrum(img, um, valid).items()})
    out.update(line_variance_share(img, valid))
    out.update(density_measures(mask, um, valid, zone))
    if wide is not None and reference is None:
        out.update(wide_vessel_measures(img, um, valid, wide))
    exclude = np.zeros(img.shape, dtype=bool)
    border = 4
    exclude[:border] = exclude[-border:] = True
    exclude[:, :border] = exclude[:, -border:] = True
    if wide is not None:
        exclude |= ndi.distance_transform_edt(~wide["mask"]) * um < 30.0
    if zone is not None and zone["ok"]:
        exclude |= ndi.binary_dilation(zone["region"], iterations=max(1, int(round(20.0 / um))))
    out.update(thin_vessel_measures(img, um, valid, v, exclude))
    for name, axis in (("rows", 0), ("cols", 1)):
        e = line_events(img, valid, v, axis)
        out.update({f"lines_{name}_{k}": val for k, val in e.items() if not isinstance(val, list)})
        aux[f"lines_{name}"] = e
    aux.update({"wide": wide, "zone": zone, "mask": mask, "V": v, "ridge_detail": out.pop("_ridge_detail", []), "wide_detail": out.pop("_wide_detail", [])})
    out["_aux"] = aux
    return out
