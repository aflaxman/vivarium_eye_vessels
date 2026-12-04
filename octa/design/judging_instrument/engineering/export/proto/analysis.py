"""Matched measurements on en face OCTA pictures: the same code for real and for rendered images.

Every function takes an exported picture (grey levels 0..255 as float), its pixel size in um and,
where a device writes something into the picture (the slab icon of AngioVue exports), a mask of
valid pixels. Nothing here knows whether a picture is real. Definitions are chosen so that they
do not depend on the pattern of the capillaries more than they must:

- large vessels: what survives a 3 x 3 grey opening (structures at least three pixels wide);
  their brightness V is the median grey level of the brightest half per cent of the opened image.
- avascular zone: the dark basin of the smoothed picture next to the image centre, eroded by 30 um.
- cross-sections: mean of five parallel profiles across a vessel, cubic interpolation, 1 um steps.
- grain: autocorrelation of the picture inside the avascular zone and inside the cores of large
  vessels, along the fast axis (x) and the slow axis (y).
- lines: rows (and columns) whose mean leaves the running median of its neighbours, and the rule
  of Li et al. 2018 (correlation with the next line below 0.4).
- replica: grey level of a deeper slab on the cores of the large vessels of the superficial slab,
  against the band 40 to 100 um beside them.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu
from skimage.morphology import disk, skeletonize


def icon_mask(shape: tuple[int, int], device: str, has_icon: bool) -> np.ndarray:
    """True where the picture is image: not on the two outermost lines (some exports darken them)
    and not on the slab icon that AngioVue exports carry in the lower left corner."""
    valid = np.zeros(shape, dtype=bool)
    valid[2:-2, 2:-2] = True
    if has_icon and device == "angiovue":
        h, w = shape
        valid[int(round(h * 268 / 304)) :, : int(round(w * 27 / 304))] = False
    return valid


# ----------------------------------------------------------------------------- grey levels


def grey_levels(img: np.ndarray, valid: np.ndarray | None = None) -> dict:
    values = img[valid] if valid is not None else img.ravel()
    q = np.percentile(values, [1, 5, 25, 50, 75, 95, 99])
    return {
        "mean": float(values.mean()),
        "sd": float(values.std()),
        "p01": float(q[0]),
        "p05": float(q[1]),
        "p25": float(q[2]),
        "p50": float(q[3]),
        "p75": float(q[4]),
        "p95": float(q[5]),
        "p99": float(q[6]),
        "share_0": float((values <= 0).mean()),
        "share_255": float((values >= 255).mean()),
    }


def histogram(img: np.ndarray, valid: np.ndarray | None = None) -> np.ndarray:
    values = img[valid] if valid is not None else img.ravel()
    return np.bincount(np.clip(np.round(values), 0, 255).astype(int), minlength=256) / values.size


# ----------------------------------------------------------------------------- large vessels, avascular zone


def large_vessels(img: np.ndarray, valid: np.ndarray | None = None) -> dict:
    """Cores of vessels at least three pixels wide, and their brightness V (grey levels)."""
    opened = ndi.grey_opening(img, size=(3, 3))
    inside = valid if valid is not None else np.ones(img.shape, dtype=bool)
    level = np.percentile(opened[inside], 99.5)
    top = (opened >= level) & inside
    v = float(np.median(img[top]))
    core = (opened >= 0.6 * v) & inside
    return {"V": v, "core": core, "opened": opened, "core_share": float(core[inside].mean())}


FOVEA: tuple[float, float] | None = None  # (row, column) of the fovea where it is known (rendered pictures)


def avascular_zone(img: np.ndarray, um: float, valid: np.ndarray | None = None, search_mm: float = 0.75) -> dict:
    """The dark basin next to the image centre. 'inner' is eroded by 30 um; ok says it can be used.

    The basin is looked for within search_mm of the image centre. Where the position of the fovea is
    known (module variable FOVEA, set for rendered pictures of networks whose gaps between capillaries
    can be darker than the zone), it is looked for within 0.15 mm of that position instead."""
    h, w = img.shape
    smooth = ndi.gaussian_filter(img, 40.0 / um)
    yy, xx = np.indices(img.shape)
    if FOVEA is None:
        radius_mm = np.hypot(yy - (h - 1) / 2, xx - (w - 1) / 2) * um / 1000.0
    else:
        radius_mm, search_mm = np.hypot(yy - FOVEA[0], xx - FOVEA[1]) * um / 1000.0, 0.15
    candidate = np.where(radius_mm <= search_mm, smooth, np.inf)
    cy, cx = np.unravel_index(np.argmin(candidate), candidate.shape)
    inside = valid if valid is not None else np.ones(img.shape, dtype=bool)
    reference = float(np.median(smooth[inside]))
    low = float(smooth[cy, cx])
    labels, _ = ndi.label(smooth < low + 0.4 * (reference - low))
    region = labels == labels[cy, cx]
    inner = ndi.binary_erosion(region, structure=disk(max(1, int(round(30.0 / um))))) & inside
    touches = region[0].any() or region[-1].any() or region[:, 0].any() or region[:, -1].any()
    area = float(region.sum() * um * um / 1e6)
    ok = (not touches) and inner.sum() * um * um / 1e6 >= 0.015 and area <= 1.5 and low < 0.6 * reference
    by_position = False
    if FOVEA is not None and not ok:
        # a network whose surround is as dark as its zone: the measurement is taken in a disc of 0.12 mm round the fovea
        region = radius_mm <= 0.12
        inner, ok, by_position = region & inside, True, True
        area = float(region.sum() * um * um / 1e6)
    return {"ok": bool(ok), "inner": inner, "region": region, "centre": (int(cy), int(cx)), "area_mm2": area, "by_position": by_position}


def background(img: np.ndarray, um: float, valid: np.ndarray | None = None) -> dict:
    """Mean and spread of the grey level inside the avascular zone, and relative to large vessels."""
    zone = avascular_zone(img, um, valid)
    vessels = large_vessels(img, valid)
    out = {"ok": zone["ok"], "V": vessels["V"], "zone_area_mm2": zone["area_mm2"], "core_share": vessels["core_share"]}
    if not zone["ok"]:
        return out
    values = img[zone["inner"]]
    out.update(
        {
            "mean": float(values.mean()),
            "sd": float(values.std()),
            "median": float(np.median(values)),
            "p95": float(np.percentile(values, 95)),
            "p99": float(np.percentile(values, 99)),
            "share_0": float((values <= 0).mean()),
            "skew": float(((values - values.mean()) ** 3).mean() / max(values.std(), 1e-6) ** 3),
            "mean_over_V": float(values.mean() / vessels["V"]),
            "sd_over_V": float(values.std() / vessels["V"]),
            "n": int(values.size),
        }
    )
    return out


# ----------------------------------------------------------------------------- grain


def masked_autocorrelation(img: np.ndarray, mask: np.ndarray, lags: tuple[tuple[int, int], ...]) -> dict:
    """Correlation of grey levels between pixels a lag apart, both inside the mask."""
    out = {}
    for dy, dx in lags:
        a = mask[: mask.shape[0] - dy, : mask.shape[1] - dx] & mask[dy:, dx:]
        if a.sum() < 60:
            out[f"{dy},{dx}"] = float("nan")
            continue
        p = img[: img.shape[0] - dy, : img.shape[1] - dx][a]
        q = img[dy:, dx:][a]
        p, q = p - p.mean(), q - q.mean()
        out[f"{dy},{dx}"] = float((p * q).mean() / max(np.sqrt((p * p).mean() * (q * q).mean()), 1e-9))
    return out


LAGS = ((0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (2, 0), (3, 0), (4, 0), (1, 1), (2, 2))


def correlation_length(acf: dict, axis: str) -> float:
    """Lag (pixels) at which the autocorrelation falls to 1/e along x or y; linear interpolation."""
    keys = [f"0,{k}" for k in range(1, 5)] if axis == "x" else [f"{k},0" for k in range(1, 5)]
    values = [1.0] + [acf[k] for k in keys]
    target = float(np.exp(-1))
    for k in range(1, 5):
        if not np.isfinite(values[k]):
            return float("nan")
        if values[k] <= target:
            return float(k - 1 + (values[k - 1] - target) / max(values[k - 1] - values[k], 1e-9))
    return 4.0


def grain(img: np.ndarray, um: float, valid: np.ndarray | None = None) -> dict:
    zone = avascular_zone(img, um, valid)
    vessels = large_vessels(img, valid)
    out: dict = {"zone_ok": zone["ok"]}
    if zone["ok"]:
        flat = img - ndi.gaussian_filter(img, 60.0 / um)
        acf = masked_autocorrelation(flat, zone["inner"], LAGS)
        out["zone_acf"] = acf
        out["zone_length_x_px"] = correlation_length(acf, "x")
        out["zone_length_y_px"] = correlation_length(acf, "y")
    core = ndi.binary_erosion(vessels["core"], structure=np.ones((3, 3), dtype=bool))
    out["vessel_core_pixels"] = int(core.sum())
    if core.sum() >= 150:
        weight = core.astype(float)
        local = ndi.gaussian_filter(img * weight, 3.0) / np.maximum(ndi.gaussian_filter(weight, 3.0), 1e-6)
        relative = np.where(core, img / np.maximum(local, 1.0) - 1.0, 0.0)
        out["vessel_cv"] = float(relative[core].std())
        out["vessel_acf"] = masked_autocorrelation(relative, core, LAGS[:2] + LAGS[4:6] + LAGS[8:9])
        out["vessel_share_255"] = float((img[core] >= 255).mean())
        out["vessel_mean_over_V"] = float(img[core].mean() / vessels["V"])
    return out


def radial_spectrum(img: np.ndarray, valid: np.ndarray | None = None, bins: int = 16) -> dict:
    """Share of the power of the picture in rings of spatial frequency (cycles per pixel, 0 to 0.5)."""
    a = img.astype(float).copy()
    if valid is not None:
        a[~valid] = a[valid].mean()
    a -= a.mean()
    window = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    power = np.abs(np.fft.fft2(a * window)) ** 2
    fy, fx = np.meshgrid(np.fft.fftfreq(a.shape[0]), np.fft.fftfreq(a.shape[1]), indexing="ij")
    f = np.hypot(fy, fx)
    edges = np.linspace(0, 0.5, bins + 1)
    ring = np.array([power[(f >= lo) & (f < hi)].sum() for lo, hi in zip(edges[:-1], edges[1:])])
    ring = ring / ring.sum()
    ratio = float(power[(np.abs(fy) > 0.25) & (np.abs(fx) < 0.1)].sum() / max(power[(np.abs(fx) > 0.25) & (np.abs(fy) < 0.1)].sum(), 1e-9))
    return {"ring_share": ring.tolist(), "share_above_0.25": float(ring[bins // 2 :].sum()), "slow_over_fast_high": ratio}


# ----------------------------------------------------------------------------- lines


def line_scores(img: np.ndarray, axis: int, reach: int = 2, valid: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """For every line (axis 1: rows, axis 0: columns) the median over the line of its difference
    to the mean of the lines `reach` before and after, in grey levels and in units of the robust
    spread of that difference over the lines of the picture. A vessel that runs along a line
    lifts a part of it and leaves the median alone; a line artifact lifts all of it."""
    a = img.astype(float) if axis == 1 else img.astype(float).T
    if valid is not None:
        ok = valid if axis == 1 else valid.T
        a = np.where(ok, a, np.nan)
    n = a.shape[0]
    difference = np.full(n, 0.0)
    with np.errstate(all="ignore"):
        middle = np.nanmedian(a[reach : n - reach] - 0.5 * (a[: n - 2 * reach] + a[2 * reach :]), axis=1)
    difference[reach : n - reach] = np.where(np.isfinite(middle), middle, 0.0)
    spread = 1.4826 * np.median(np.abs(difference - np.median(difference)))
    return difference, difference / max(spread, 0.5)  # half a grey level at least: saturated pictures have no spread


def line_statistics(img: np.ndarray, valid: np.ndarray | None = None, z_limit: float = 8.0) -> dict:
    """Line artifacts along x (rows) and along y (columns).

    bright, dark: number of runs of lines whose score (line_scores) is beyond z_limit; the score of
    the lines of a clean picture stays below 7 on every device looked at.
    lines_below_0.4, pairs_below_0.4: the rule of Li et al. 2018 (correlation with the next line).
    jitter: robust spread of the high-pass part of the line means over the mean grey level."""
    a = img.astype(float)
    inside = valid if valid is not None else np.ones(a.shape, dtype=bool)
    out: dict = {}
    for name, axis in (("rows", 1), ("columns", 0)):
        count = inside.sum(axis=axis)
        means = np.where(count > 0.7 * a.shape[axis], (a * inside).sum(axis=axis) / np.maximum(count, 1), np.nan)
        filled = np.where(np.isfinite(means), means, np.nanmedian(means))
        residual = filled - ndi.median_filter(filled, size=9, mode="nearest")
        mad = 1.4826 * np.median(np.abs(residual - np.median(residual)))
        difference, z = line_scores(a, axis, 2, valid)
        bright, dark = z > z_limit, z < -z_limit
        # the lines beside a bright line score negative: they are its flanks, not dark lines
        dark &= ~ndi.binary_dilation(bright, iterations=2)
        bright_runs, n_bright = ndi.label(bright)
        dark_runs, n_dark = ndi.label(dark)
        lines = a if axis == 1 else a.T
        ok = inside if axis == 1 else inside.T
        corr = np.full(lines.shape[0] - 1, np.nan)
        for i in range(lines.shape[0] - 1):
            both = ok[i] & ok[i + 1]
            if both.sum() > 0.7 * lines.shape[1]:
                p, q = lines[i][both], lines[i + 1][both]
                p, q = p - p.mean(), q - q.mean()
                corr[i] = (p * q).mean() / max(np.sqrt((p * p).mean() * (q * q).mean()), 1e-9)
        finite = corr[np.isfinite(corr)]
        low = np.zeros(lines.shape[0], dtype=bool)
        below = np.where(np.isfinite(corr), corr < 0.4, False)
        low[1:-1] = below[:-1] & below[1:]
        out[name] = {
            "jitter": float(mad / max(filled.mean(), 1e-6)),
            "bright": int(n_bright),
            "dark": int(n_dark),
            "bright_width": float(bright.sum() / max(n_bright, 1)),
            "dark_width": float(dark.sum() / max(n_dark, 1)),
            "bright_step": float(np.max(difference[bright])) if n_bright else 0.0,
            "dark_step": float(np.min(difference[dark])) if n_dark else 0.0,
            "max_z": float(z.max()),
            "min_z": float(z.min()),
            "neighbour_corr_median": float(np.median(finite)) if finite.size else float("nan"),
            "neighbour_corr_p05": float(np.percentile(finite, 5)) if finite.size else float("nan"),
            "pairs_below_0.4": int(below.sum()),
            "lines_below_0.4": int(ndi.label(low)[1]),
        }
    return out


# ----------------------------------------------------------------------------- cross-sections


def _first_valley(profile: np.ndarray, start: int, step: int) -> int:
    """Index of the first local minimum walking from start in direction step (tolerance 1 % of range)."""
    tolerance = 0.01 * (profile.max() - profile.min() + 1e-9)
    best = start
    i = start
    while 0 <= i + step < profile.size:
        i += step
        if profile[i] < profile[best]:
            best = i
        elif profile[i] > profile[best] + 6 * tolerance:
            break
    return best


def _crossing(profile: np.ndarray, level: float, start: int, stop: int, step: int) -> float:
    """Position (index, fractional) where the profile first falls to level walking from start to stop."""
    i = start
    while i != stop:
        j = i + step
        if profile[j] <= level <= profile[i] or profile[j] >= level >= profile[i]:
            if profile[i] == profile[j]:
                return float(i)
            return float(i + step * (profile[i] - level) / (profile[i] - profile[j]))
        i = j
    return float("nan")


def measure_profile(profile: np.ndarray, step_um: float = 1.0, centre_window_um: float = 15.0) -> dict | None:
    """Width at half height, width between the steepest points, and 20-80 % edge widths."""
    n = profile.size
    mid = n // 2
    smooth = ndi.gaussian_filter1d(profile, 2.0 / step_um)
    window = int(round(centre_window_um / step_um))
    peak = mid - window + int(np.argmax(smooth[mid - window : mid + window + 1]))
    left, right = _first_valley(smooth, peak, -1), _first_valley(smooth, peak, +1)
    if left == peak or right == peak or left <= 1 or right >= n - 2:
        return None
    top = float(smooth[peak])
    base_l, base_r = float(smooth[left]), float(smooth[right])
    if top - max(base_l, base_r) <= 0:
        return None
    half_l = _crossing(smooth, 0.5 * (top + base_l), peak, left, -1)
    half_r = _crossing(smooth, 0.5 * (top + base_r), peak, right, +1)
    e20_l = _crossing(smooth, base_l + 0.2 * (top - base_l), peak, left, -1)
    e80_l = _crossing(smooth, base_l + 0.8 * (top - base_l), peak, left, -1)
    e20_r = _crossing(smooth, base_r + 0.2 * (top - base_r), peak, right, +1)
    e80_r = _crossing(smooth, base_r + 0.8 * (top - base_r), peak, right, +1)
    slope = np.gradient(smooth)
    steep_l = left + int(np.argmax(slope[left : peak + 1]))
    steep_r = peak + int(np.argmin(slope[peak : right + 1]))
    if not np.isfinite([half_l, half_r, e20_l, e80_l, e20_r, e80_r]).all():
        return None
    return {
        "fwhm": (half_r - half_l) * step_um,
        "steepest": (steep_r - steep_l) * step_um,
        "edge_left": (e80_l - e20_l) * step_um,
        "edge_right": (e20_r - e80_r) * step_um,
        "peak": top,
        "base_left": base_l,
        "base_right": base_r,
        "valley_span": (right - left) * step_um,
    }


def orientation(img: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Angle of the normal to the local structure (radians; x along columns) and its coherence."""
    smooth = ndi.gaussian_filter(img, 1.0)
    gy, gx = np.gradient(smooth)
    jxx, jxy, jyy = (ndi.gaussian_filter(t, 2.0) for t in (gx * gx, gx * gy, gy * gy))
    angle = 0.5 * np.arctan2(2 * jxy, jxx - jyy)
    coherence = np.sqrt((jxx - jyy) ** 2 + 4 * jxy**2) / np.maximum(jxx + jyy, 1e-9)
    return angle, coherence


def spline(img: np.ndarray) -> np.ndarray:
    """Cubic spline coefficients of a picture, computed once for many profiles."""
    return ndi.spline_filter(img.astype(float), order=3, mode="nearest")


def sample_profile(
    coefficients: np.ndarray, y: float, x: float, angle: float, um: float, reach_um: float, average: int = 5
) -> np.ndarray:
    """Mean of `average` parallel profiles across a vessel through (y, x); 1 um steps, cubic.

    `coefficients` is spline(img). The profiles lie one pixel apart along the vessel."""
    s = np.arange(-reach_um, reach_um + 0.5, 1.0) / um
    nx, ny = np.cos(angle), np.sin(angle)
    tx, ty = -ny, nx
    offsets = np.arange(average) - (average - 1) / 2
    ys = y + s[None, :] * ny + offsets[:, None] * ty
    xs = x + s[None, :] * nx + offsets[:, None] * tx
    return ndi.map_coordinates(coefficients, [ys, xs], order=3, mode="nearest", prefilter=False).mean(axis=0)


def cross_sections(
    img: np.ndarray, um: float, valid: np.ndarray | None = None, limit: int = 2500, seed: int = 0, reach_um: float = 90.0
) -> list[dict]:
    """Cross-sections at points of the skeleton of the Otsu mask where the structure is straight."""
    a = img.astype(float)
    inside = valid if valid is not None else np.ones(a.shape, dtype=bool)
    mask = a > threshold_otsu(a[inside])
    skeleton = skeletonize(mask) & inside
    angle, coherence = orientation(a)
    border = int(np.ceil(reach_um / um)) + 3
    skeleton[:border] = skeleton[-border:] = False
    skeleton[:, :border] = skeleton[:, -border:] = False
    if valid is not None:
        skeleton &= ndi.binary_erosion(valid, iterations=border)
    ys, xs = np.nonzero(skeleton & (coherence > 0.5))
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(ys))[:limit]
    floor = float(np.percentile(a[inside], 5))
    coefficients = spline(a)
    out = []
    for i in order:
        profile = sample_profile(coefficients, ys[i], xs[i], angle[ys[i], xs[i]], um, reach_um)
        m = measure_profile(profile)
        if m is None:
            continue
        m["isolated"] = bool(max(m["base_left"], m["base_right"]) <= m["peak"] - 0.5 * (m["peak"] - floor))
        m["y"], m["x"] = int(ys[i]), int(xs[i])
        out.append(m)
    return out


WIDTH_BINS = ((14.0, 18.0), (18.0, 22.0), (22.0, 26.0), (26.0, 32.0), (32.0, 40.0), (40.0, 50.0), (50.0, 65.0), (65.0, 90.0), (90.0, 140.0))


def width_summary(sections: list[dict], v: float) -> dict:
    """Capillaries: isolated ridges up to 30 um at half height. Large: at least 40 um at half height."""
    def stats(values: list[float]) -> dict:
        if len(values) < 8:
            return {"n": len(values)}
        q = np.percentile(values, [10, 25, 50, 75, 90])
        return {"n": len(values), "p10": float(q[0]), "p25": float(q[1]), "median": float(q[2]), "p75": float(q[3]), "p90": float(q[4]), "min": float(np.min(values))}

    isolated = [m for m in sections if m["isolated"]]
    thin = [m for m in isolated if m["fwhm"] <= 30.0]
    wide = [m for m in isolated if m["fwhm"] >= 40.0]
    by_width = {}
    for lo, hi in WIDTH_BINS:
        peaks = [m["peak"] / v for m in isolated if lo <= m["fwhm"] < hi]
        by_width[f"{lo:.0f}-{hi:.0f}"] = {"n": len(peaks), "median": float(np.median(peaks)) if len(peaks) >= 5 else float("nan")}
    return {
        "peak_by_width": by_width,
        "n_sections": len(sections),
        "n_isolated": len(isolated),
        "all_fwhm": stats([m["fwhm"] for m in isolated]),
        "thin_fwhm": stats([m["fwhm"] for m in thin]),
        "thin_steepest": stats([m["steepest"] for m in thin]),
        "thin_peak_over_V": stats([m["peak"] / v for m in thin]),
        "thin_contrast_over_V": stats([(m["peak"] - 0.5 * (m["base_left"] + m["base_right"])) / v for m in thin]),
        "wide_edge": stats([e for m in wide for e in (m["edge_left"], m["edge_right"])]),
        "wide_fwhm": stats([m["fwhm"] for m in wide]),
        "wide_peak_over_V": stats([m["peak"] / v for m in wide]),
    }


# ----------------------------------------------------------------------------- deeper slabs


def replica(deep: np.ndarray, superficial: np.ndarray, um: float, valid: np.ndarray | None = None) -> dict:
    """Copy (positive) or shadow (negative) of the large superficial vessels in a deeper slab."""
    inside = valid if valid is not None else np.ones(deep.shape, dtype=bool)
    vessels = large_vessels(superficial, valid)
    core = ndi.binary_erosion(vessels["core"], structure=np.ones((3, 3), dtype=bool)) & inside
    near = ndi.binary_dilation(vessels["core"], structure=disk(max(1, int(round(40.0 / um)))))
    far = ndi.binary_dilation(vessels["core"], structure=disk(max(2, int(round(100.0 / um)))))
    band = far & ~near & inside
    zone = avascular_zone(superficial, um, valid)
    if zone["ok"]:
        band &= ~ndi.binary_dilation(zone["region"], structure=disk(max(1, int(round(60.0 / um)))))
    a, b = deep[inside].astype(float), superficial[inside].astype(float)
    a, b = a - a.mean(), b - b.mean()
    out = {
        "pearson": float((a * b).mean() / max(np.sqrt((a * a).mean() * (b * b).mean()), 1e-9)),
        "core_pixels": int(core.sum()),
    }
    if core.sum() >= 100 and band.sum() >= 100:
        on, beside = float(deep[core].mean()), float(deep[band].mean())
        out.update({"on_vessels": on, "beside": beside, "contrast": (on - beside) / max(beside, 1e-6), "superficial_V": vessels["V"]})
        out["on_over_superficial_V"] = on / vessels["V"]
    return out


def surround(img: np.ndarray, um: float, valid: np.ndarray | None = None) -> dict:
    """Grey level against distance from the cores of large vessels, outside the avascular zone:
    the dip beside them (20 to 40 um) and the level far from them (100 to 180 um), over V."""
    inside = valid if valid is not None else np.ones(img.shape, dtype=bool)
    vessels = large_vessels(img, valid)
    core = ndi.binary_opening(vessels["core"], structure=np.ones((3, 3), dtype=bool))
    if core.sum() < 100:
        return {}
    keep = inside.copy()
    zone = avascular_zone(img, um, valid)
    if zone["ok"]:
        keep &= ~ndi.binary_dilation(zone["region"], iterations=max(1, int(round(80.0 / um))))
    distance = ndi.distance_transform_edt(~core) * um
    near, far = keep & (distance > 20) & (distance <= 40), keep & (distance > 100) & (distance <= 180)
    if near.sum() < 100 or far.sum() < 100:
        return {}
    v = vessels["V"]
    return {
        "near_mean_over_V": float(img[near].mean() / v),
        "far_mean_over_V": float(img[far].mean() / v),
        "far_p10_over_V": float(np.percentile(img[far], 10) / v),
        "far_p50_over_V": float(np.percentile(img[far], 50) / v),
        "far_p90_over_V": float(np.percentile(img[far], 90) / v),
        "far_share_0": float((img[far] <= 0).mean()),
        "dip": float(img[near].mean() / img[far].mean()),
    }


def row_dependence(img: np.ndarray, valid: np.ndarray | None = None) -> dict:
    """Change of the grey level off the large vessels of a line, per unit share of the line that
    lies on large vessels, over V: negative where the mean of a B-scan is subtracted (rows, columns)."""
    inside = valid if valid is not None else np.ones(img.shape, dtype=bool)
    vessels = large_vessels(img, valid)
    out = {}
    for name, axis in (("rows", 1), ("columns", 0)):
        a = img if axis == 1 else img.T
        ok = inside if axis == 1 else inside.T
        core = vessels["core"] if axis == 1 else vessels["core"].T
        off = ok & ~ndi.binary_dilation(core, iterations=2)
        share = core.mean(axis=1)
        level = np.array([line[k].mean() if k.sum() > 20 else np.nan for line, k in zip(a, off)])
        high = lambda t: t - ndi.median_filter(np.where(np.isfinite(t), t, np.nanmedian(t)), size=15, mode="nearest")
        f, m = high(share), high(level)
        keep = np.isfinite(m)
        out[name] = float(np.polyfit(f[keep], m[keep], 1)[0] / vessels["V"]) if keep.sum() > 30 and f[keep].std() > 0 else float("nan")
    return out


def everything(img: np.ndarray, um: float, valid: np.ndarray | None = None, widths: bool = True, seed: int = 0) -> dict:
    out = {
        "grey": grey_levels(img, valid),
        "background": background(img, um, valid),
        "grain": grain(img, um, valid),
        "spectrum": radial_spectrum(img, valid),
        "lines": line_statistics(img, valid),
        "surround": surround(img, um, valid),
        "row_dependence": row_dependence(img, valid),
    }
    if widths:
        out["widths"] = width_summary(cross_sections(img, um, valid, seed=seed), out["background"]["V"])
    return out
