"""Matched measurements on en face OCTA pictures.

Every function takes a grey picture (float, 0 to 255) and its pixel size and needs no label,
so that the same code runs on the export of a real device and on a rendering of its preset.
Where a rendering knows more (the lumen under a profile), the caller adds it afterwards.

    avascular_core     largest vessel-free disc near the centre, shrunk: where background is read
    vessel_plateau     grey level at the middle of the widest vessels
    background         mean, spread, grain (autocorrelation) and line share of the background
    grey_levels        quantiles of the picture and the shares of pure black and pure white
    ridge_profiles     mean cross-sections of straight vessel stretches: width at half height,
                       width by the derivative rule of Mo 2016, peak, edge steepness
    slab_relation      a deeper slab against the superficial one: correlation and replica index
    line_events        bright, dark and broken lines along the fast axis and across it
    radial_spectrum    radially averaged power spectrum
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage
from skimage.filters import threshold_otsu
from skimage.morphology import skeletonize

PROFILE_REACH_UM = 60.0
PROFILE_STEP_UM = 1.0
WINDOW_UM = 100.0


def _valid(img: np.ndarray, valid: np.ndarray | None) -> np.ndarray:
    return np.ones(img.shape, bool) if valid is None else valid


def avascular_core(
    img: np.ndarray, um: float, valid: np.ndarray | None = None, radius_um: float = 120.0, window_mm: float = 1.2
) -> dict:
    """The darkest disc of fixed radius near the middle of the picture: where background is read.

    A fixed radius keeps the measurement the same for every eye and for renderings; in an eye
    without an avascular zone of that size the disc holds capillaries, which a median over a set
    of pictures tolerates. gap_radius_px is the distance from the centre of the disc to the
    nearest vessel of the coarse picture (the size of the avascular zone, roughly).
    """
    valid = _valid(img, valid)
    data = np.where(valid, img.astype(float), np.nan)
    h, w = img.shape
    yy, xx = np.mgrid[:h, :w]
    r = radius_um / um
    k = int(np.ceil(r))
    ky, kx = np.mgrid[-k : k + 1, -k : k + 1]
    disc = (ky**2 + kx**2 <= r**2).astype(float)
    filled = np.where(valid, img.astype(float), 0.0)
    total = ndimage.convolve(filled, disc, mode="constant")
    weight = ndimage.convolve(valid.astype(float), disc, mode="constant")
    mean = np.where(weight >= 0.98 * disc.sum(), total / np.maximum(weight, 1.0), np.inf)
    half = 500.0 * window_mm / um
    central = (np.abs(yy - (h - 1) / 2) <= half) & (np.abs(xx - (w - 1) / 2) <= half)
    scored = np.where(central, mean, np.inf)
    cy, cx = np.unravel_index(int(np.argmin(scored)), scored.shape)
    mask = ((yy - cy) ** 2 + (xx - cx) ** 2 <= r**2) & valid
    coarse = ndimage.gaussian_filter(np.where(valid, img.astype(float), 0.0), 20.0 / um)
    vessel = (coarse > threshold_otsu(coarse[valid])) | ~valid
    gap = float(ndimage.distance_transform_edt(~vessel)[cy, cx])
    del data
    return {"cy": int(cy), "cx": int(cx), "radius_px": r, "gap_radius_px": gap, "gap_radius_um": gap * um, "mask": mask}


def vessel_plateau(img: np.ndarray, um: float, valid: np.ndarray | None = None) -> dict:
    """Grey level in the middle of the widest vessels (apparent width of about 40 um or more)."""
    valid = _valid(img, valid)
    smooth = ndimage.gaussian_filter(img.astype(float), 0.5)
    level = threshold_otsu(smooth[valid])
    mask = (smooth > level) & valid
    distance = ndimage.distance_transform_edt(mask)
    need = max(1.5, 20.0 / um)
    core = distance >= need
    labels, count = ndimage.label(core, structure=np.ones((3, 3)))
    if count:
        sizes = ndimage.sum(core, labels, index=np.arange(1, count + 1))
        keep = np.isin(labels, 1 + np.nonzero(sizes >= 12)[0])
    else:
        keep = core
    values = img[keep]
    high = float(np.percentile(smooth[valid], 99.5))
    if values.size < 30:
        return {"plateau": high, "pixels": int(values.size), "p995": high, "from_core": False, "mask": keep}
    return {
        "plateau": float(np.median(values)),
        "spread": float(1.4826 * np.median(np.abs(values - np.median(values)))),
        "pixels": int(values.size),
        "p995": high,
        "from_core": True,
        "mask": keep,
    }


def _masked_autocorrelation(img: np.ndarray, mask: np.ndarray, dy: int, dx: int) -> float:
    a = img[: img.shape[0] - dy, : img.shape[1] - dx]
    b = img[dy:, dx:]
    both = mask[: img.shape[0] - dy, : img.shape[1] - dx] & mask[dy:, dx:]
    if both.sum() < 20:
        return float("nan")
    mean = img[mask].mean()
    var = img[mask].var()
    if var <= 0:
        return float("nan")
    return float(((a[both] - mean) * (b[both] - mean)).mean() / var)


def _line_share(img: np.ndarray, mask: np.ndarray, axis: int) -> float:
    """Share of the variance inside the mask that whole lines (rows for axis 0) carry."""
    data = np.where(mask, img, np.nan)
    if axis == 1:
        data, mask = data.T, mask.T
    counts = mask.sum(axis=1)
    rows = counts >= 8
    if rows.sum() < 6:
        return float("nan")
    var = np.nanvar(data[mask]) if axis == 0 else np.nanvar(data[mask])
    means = np.nanmean(np.where(mask[rows], data[rows], np.nan), axis=1)
    expected = float(np.mean(var / counts[rows]))
    return float((np.var(means) - expected) / var) if var > 0 else float("nan")


def background(img: np.ndarray, mask: np.ndarray) -> dict:
    """Level, spread and grain of the picture inside the mask (the core of the avascular zone)."""
    values = img[mask].astype(float)
    out = {"pixels": int(values.size)}
    if values.size < 30:
        return out
    out.update(
        mean=float(values.mean()),
        sd=float(values.std()),
        median=float(np.median(values)),
        p95=float(np.percentile(values, 95)),
        zero_share=float((values <= 0.5).mean()),
    )
    data = img.astype(float)
    for name, (dy, dx) in {"x1": (0, 1), "x2": (0, 2), "x3": (0, 3), "y1": (1, 0), "y2": (2, 0), "y3": (3, 0)}.items():
        out["acf_" + name] = _masked_autocorrelation(data, mask, dy, dx)
    out["row_share"] = _line_share(data, mask, 0)
    out["col_share"] = _line_share(data, mask, 1)
    return out


def grey_levels(img: np.ndarray, valid: np.ndarray | None = None) -> dict:
    values = img[_valid(img, valid)].astype(float)
    quantiles = np.percentile(values, [1, 5, 10, 25, 50, 75, 90, 95, 99])
    out = {f"p{q:02d}": float(v) for q, v in zip([1, 5, 10, 25, 50, 75, 90, 95, 99], quantiles)}
    out.update(mean=float(values.mean()), sd=float(values.std()))
    out.update(zero_share=float((values <= 0.5).mean()), white_share=float((values >= 254.5).mean()))
    return out


def _crossing(profile: np.ndarray, start: int, step: int, level: float) -> float | None:
    """Sub-sample index where the profile first falls below the level, walking from start."""
    i = start
    while 0 <= i + step < len(profile):
        here, there = profile[i], profile[i + step]
        if there < level <= here:
            return i + step * (here - level) / (here - there)
        i += step
    return None


def profile_measures(profile: np.ndarray, step_um: float = PROFILE_STEP_UM) -> dict | None:
    """Width at half height (each side against its own valley), derivative width and edges."""
    n = len(profile)
    mid = n // 2
    reach = int(round(15.0 / step_um))
    smooth = ndimage.gaussian_filter1d(profile, 1.5 / step_um)
    peak_at = mid - reach + int(np.argmax(smooth[mid - reach : mid + reach + 1]))
    peak = float(smooth[peak_at])
    left_valley = int(np.argmin(smooth[:peak_at])) if peak_at > 2 else 0
    right_valley = peak_at + int(np.argmin(smooth[peak_at:]))
    base_left, base_right = float(smooth[left_valley]), float(smooth[right_valley])
    if peak - max(base_left, base_right) <= 0:
        return None
    left = _crossing(smooth, peak_at, -1, base_left + 0.5 * (peak - base_left))
    right = _crossing(smooth, peak_at, 1, base_right + 0.5 * (peak - base_right))
    if left is None or right is None:
        return None
    gradient = np.gradient(ndimage.gaussian_filter1d(profile, 2.0 / step_um))
    lo, hi = max(left_valley, 1), min(right_valley, n - 2)
    if hi - lo < 4:
        return None
    rising = lo + int(np.argmax(gradient[lo : peak_at + 1])) if peak_at > lo else lo
    falling = peak_at + int(np.argmin(gradient[peak_at : hi + 1]))
    edges = []
    for step, base in ((-1, base_left), (1, base_right)):
        a = _crossing(smooth, peak_at, step, base + 0.8 * (peak - base))
        b = _crossing(smooth, peak_at, step, base + 0.2 * (peak - base))
        if a is not None and b is not None:
            edges.append(abs(b - a) * step_um)
    return {
        "fwhm_um": float((right - left) * step_um),
        "derivative_um": float((falling - rising) * step_um),
        "peak": peak,
        "base_left": base_left,
        "base_right": base_right,
        "edge_20_80_um": float(np.mean(edges)) if edges else float("nan"),
        "offset_um": float((peak_at - mid) * step_um),
        "centre_dip": float((smooth[int(round((left + right) / 2))] - peak) / max(peak - max(base_left, base_right), 1e-9)),
    }


def ridge_profiles(
    img: np.ndarray, um: float, valid: np.ndarray | None = None, floor: float | None = None, plateau: float | None = None
) -> list[dict]:
    """Mean cross-sections of straight stretches of vessel, about 100 um long, found without labels.

    floor and plateau (grey of the background and of wide vessels) set which ridges count as
    isolated: on each side the profile must come back at least half way to the floor.
    """
    valid = _valid(img, valid)
    data = img.astype(float)
    smooth = ndimage.gaussian_filter(data, 0.7)
    local = ndimage.gaussian_filter(data, 50.0 / um)
    spread = float(np.std(smooth[valid] - local[valid]))
    mask = (smooth > local + 0.3 * spread) & valid
    skeleton = skeletonize(mask)
    neighbours = ndimage.convolve(skeleton.astype(int), np.ones((3, 3), int), mode="constant") - 1
    simple = skeleton & (neighbours <= 2)
    labels, count = ndimage.label(simple, structure=np.ones((3, 3)))
    window = max(6, int(round(WINDOW_UM / um)))
    offsets = np.arange(-PROFILE_REACH_UM, PROFILE_REACH_UM + 0.5 * PROFILE_STEP_UM, PROFILE_STEP_UM)
    found = []
    slices = ndimage.find_objects(labels)
    for index, box in enumerate(slices, start=1):
        if box is None:
            continue
        ys, xs = np.nonzero(labels[box] == index)
        if len(ys) < window:
            continue
        points = np.column_stack([ys + box[0].start, xs + box[1].start]).astype(float)
        axis = np.linalg.svd(points - points.mean(axis=0), full_matrices=False)[2][0]
        order = np.argsort((points - points.mean(axis=0)) @ axis)
        points = points[order]
        for start in range(0, len(points) - window + 1, window):
            chunk = points[start : start + window]
            centre = chunk.mean(axis=0)
            u, s, vt = np.linalg.svd(chunk - centre, full_matrices=False)
            direction = vt[0]
            residual = float(np.sqrt(np.mean(((chunk - centre) @ vt[1]) ** 2)))
            if residual > 0.5:
                continue
            normal = np.array([-direction[1], direction[0]])
            half = 0.5 * (window - 1)
            along = np.linspace(-half, half, 2 * window)
            cy = centre[0] + along[:, None] * direction[0] + offsets[None, :] / um * normal[0]
            cx = centre[1] + along[:, None] * direction[1] + offsets[None, :] / um * normal[1]
            if cy.min() < 0 or cx.min() < 0 or cy.max() > img.shape[0] - 1 or cx.max() > img.shape[1] - 1:
                continue
            if not valid[np.round(cy).astype(int), np.round(cx).astype(int)].all():
                continue
            sampled = ndimage.map_coordinates(data, [cy, cx], order=1)
            profile = sampled.mean(axis=0)
            measures = profile_measures(profile)
            if measures is None:
                continue
            measures.update(y=float(centre[0]), x=float(centre[1]), dy=float(direction[0]), dx=float(direction[1]))
            if floor is not None:
                depth = measures["peak"] - floor
                returned = min(measures["peak"] - measures["base_left"], measures["peak"] - measures["base_right"])
                measures["isolated"] = bool(depth > 0 and returned >= 0.5 * depth)
                if plateau is not None and plateau > floor:
                    measures["peak_rel"] = float((measures["peak"] - floor) / (plateau - floor))
            measures["profile"] = profile
            found.append(measures)
    return found


def summarise_ridges(ridges: list[dict]) -> dict:
    """Numbers that describe the ridges of one picture or of a set of pictures."""
    isolated = [r for r in ridges if r.get("isolated", True)]
    widths = np.array([r["fwhm_um"] for r in isolated])
    out = {"ridges": len(ridges), "isolated": len(isolated)}
    if len(widths) < 5:
        return out
    thin = widths < 30.0
    wide = widths >= 35.0
    out.update(
        fwhm_p05=float(np.percentile(widths, 5)),
        fwhm_p10=float(np.percentile(widths, 10)),
        fwhm_p25=float(np.percentile(widths, 25)),
        fwhm_p50=float(np.percentile(widths, 50)),
        fwhm_min=float(widths.min()),
        thin_share=float(thin.mean()),
    )
    if thin.sum() >= 5:
        thin_ridges = [r for r, t in zip(isolated, thin) if t]
        out.update(
            thin_fwhm_median=float(np.median(widths[thin])),
            thin_fwhm_p10=float(np.percentile(widths[thin], 10)),
            thin_derivative_median=float(np.median([r["derivative_um"] for r in thin_ridges])),
        )
        rel = [r["peak_rel"] for r in thin_ridges if "peak_rel" in r]
        if rel:
            out.update(thin_peak_rel_median=float(np.median(rel)), thin_peak_rel_p90=float(np.percentile(rel, 90)))
    if wide.sum() >= 3:
        wide_ridges = [r for r, t in zip(isolated, wide) if t]
        edges = np.array([r["edge_20_80_um"] for r in wide_ridges])
        out.update(
            wide_count=int(wide.sum()),
            wide_edge_20_80_median=float(np.nanmedian(edges)),
            wide_centre_dip_median=float(np.median([r["centre_dip"] for r in wide_ridges])),
        )
    return out


def slab_relation(
    superficial: np.ndarray, deep: np.ndarray, um: float, valid: np.ndarray | None = None, core: dict | None = None
) -> dict:
    """How much of the superficial picture is in the deeper one.

    r_all: Pearson correlation of the two pictures; r_outside: without the avascular zone
    (which both share); replica: mean of the deeper picture under wide superficial vessels minus
    its mean beside them, in units of the 5 to 95 % range of the deeper picture. Positive: a
    bright copy; negative: a shadow. copy_share: the same difference in units of what the
    vessels themselves stand out by in the superficial picture (does not depend on how much
    the deeper slab holds of its own).
    """
    valid = _valid(superficial, valid)
    out = {"r_all": float(np.corrcoef(superficial[valid], deep[valid])[0, 1])}
    outside = valid.copy()
    if core is not None:
        yy, xx = np.mgrid[: superficial.shape[0], : superficial.shape[1]]
        outside &= (yy - core["cy"]) ** 2 + (xx - core["cx"]) ** 2 > (1.3 * max(core["gap_radius_px"], core["radius_px"])) ** 2
    out["r_outside"] = float(np.corrcoef(superficial[outside], deep[outside])[0, 1])
    wide = vessel_plateau(superficial, um, valid)["mask"]
    if wide.sum() < 30:
        out["replica"] = float("nan")
        return out
    under = ndimage.binary_dilation(wide, iterations=1) & outside
    near = ndimage.binary_dilation(wide, iterations=max(3, int(round(40.0 / um))))
    far = ndimage.binary_dilation(wide, iterations=max(6, int(round(90.0 / um))))
    beside = far & ~near & outside
    scale = float(np.percentile(deep[outside], 95) - np.percentile(deep[outside], 5))
    out["replica"] = float((deep[under].mean() - deep[beside].mean()) / scale) if scale > 0 and beside.any() else float("nan")
    if beside.any():
        own = float(superficial[under].mean() - superficial[beside].mean())
        out["under_minus_beside"] = float(deep[under].mean() - deep[beside].mean())
        out["copy_share"] = out["under_minus_beside"] / own if own > 0 else float("nan")
    out["under_pixels"] = int(under.sum())
    return out


def _events(flags: np.ndarray) -> list[tuple[int, int]]:
    events, start = [], None
    for i, flag in enumerate(flags):
        if flag and start is None:
            start = i
        if not flag and start is not None:
            events.append((start, i - start))
            start = None
    if start is not None:
        events.append((start, len(flags) - start))
    return events


def line_events(img: np.ndarray, valid: np.ndarray | None = None, strength: float = 6.0) -> dict:
    """Lines that differ from their neighbours over their whole length.

    For rows and for columns. Brightness: each pixel minus the running median of nine lines
    across the line direction; the statistic of a line is the mean of the middle half of that
    difference along the line, so a vessel that happens to run along a line does not count (it
    covers part of the line only), while a line that the eye moved during does. Breaks: the correlation of each line
    with the next against its running median. A line counts when its statistic is further out
    than `strength` robust standard deviations of all lines. Also counted: lines whose
    correlation with the next is below 0.4 (the rule of Li 2018).
    """
    valid = _valid(img, valid)
    out = {}
    for name, picture, good in (("rows", img.astype(float), valid), ("cols", img.astype(float).T, valid.T)):
        trend = ndimage.median_filter(picture, size=(9, 1), mode="nearest")
        difference = np.sort(np.where(good, picture - trend, np.nan), axis=1)  # NaN sorts last
        counts = good.sum(axis=1)
        delta = np.array(
            [row[n // 4 : n - n // 4].mean() if n >= 8 else 0.0 for row, n in zip(difference, counts)]
        )  # mean of the middle half of the line: continuous, and blind to a vessel along the line
        robust = max(1.4826 * np.median(np.abs(delta - np.median(delta))), 0.5)
        bright = _events(delta > strength * robust)
        dark = _events(delta < -strength * robust)
        data = np.where(good, picture, np.nan)
        a, b = data[:-1], data[1:]
        am, bm = a - np.nanmean(a, axis=1, keepdims=True), b - np.nanmean(b, axis=1, keepdims=True)
        corr = np.nansum(am * bm, axis=1) / np.sqrt(np.nansum(am**2, axis=1) * np.nansum(bm**2, axis=1) + 1e-12)
        ctrend = ndimage.median_filter(corr, size=15, mode="nearest")
        cdelta = corr - ctrend
        crobust = 1.4826 * np.median(np.abs(cdelta - np.median(cdelta))) + 1e-9
        breaks = _events(cdelta < -strength * crobust)
        out[name] = {
            "bright": len(bright),
            "dark": len(dark),
            "breaks": len(breaks),
            "bright_at": [int(s) for s, _ in bright],
            "dark_at": [int(s) for s, _ in dark],
            "bright_widths": [w for _, w in bright],
            "dark_widths": [w for _, w in dark],
            "bright_excess": [float(delta[s : s + w].max()) for s, w in bright],
            "dark_excess": [float(delta[s : s + w].min()) for s, w in dark],
            "low_correlation_lines": int((corr < 0.4).sum()),
            "median_correlation": float(np.median(corr)),
            "line_noise": float(robust),
        }
    return out


def radial_spectrum(img: np.ndarray, bins: int = 24) -> dict:
    """Radially averaged power spectrum (cycles per pixel, up to 0.5) of the picture minus its mean."""
    data = img.astype(float)
    n = min(data.shape)
    data = data[:n, :n] - data[:n, :n].mean()
    window = np.hanning(n)[:, None] * np.hanning(n)[None, :]
    power = np.abs(np.fft.fft2(data * window)) ** 2
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing="ij")
    radius = np.hypot(fy, fx)
    edges = np.linspace(0.0, 0.5, bins + 1)
    which = np.digitize(radius.ravel(), edges) - 1
    spectrum = np.array([power.ravel()[which == i].mean() if (which == i).any() else np.nan for i in range(bins)])
    total = np.nansum(spectrum)
    centres = 0.5 * (edges[:-1] + edges[1:])
    low = np.nanmean(spectrum[(centres >= 0.05) & (centres < 0.2)])
    high = np.nanmean(spectrum[(centres >= 0.3) & (centres < 0.5)])
    return {
        "frequency": centres.tolist(),
        "power": (spectrum / total).tolist(),
        "high_over_low": float(high / low),
        "anisotropy": float(
            np.mean(power[(np.abs(fy) > 0.3) & (np.abs(fx) < 0.1)]) / np.mean(power[(np.abs(fx) > 0.3) & (np.abs(fy) < 0.1)])
        ),
    }


def measure_picture(img: np.ndarray, um: float, valid: np.ndarray | None = None, profiles: bool = True) -> dict:
    """All single-picture measurements; ridge profiles are summarised."""
    valid = _valid(img, valid)
    core = avascular_core(img, um, valid)
    plateau = vessel_plateau(img, um, valid)
    back = background(img, core["mask"])
    out = {
        "core": {k: v for k, v in core.items() if k != "mask"},
        "plateau": {k: v for k, v in plateau.items() if k != "mask"},
        "background": back,
        "grey": grey_levels(img, valid),
        "lines": line_events(img, valid),
        "spectrum": radial_spectrum(img),
    }
    if "mean" in back and plateau["plateau"] > 0:
        out["background_rel"] = {"mean": back["mean"] / plateau["plateau"], "sd": back["sd"] / plateau["plateau"]}
    if profiles:
        ridges = ridge_profiles(img, um, valid, floor=back.get("mean"), plateau=plateau["plateau"])
        out["ridges"] = summarise_ridges(ridges)
        out["_ridge_list"] = ridges
    return out
