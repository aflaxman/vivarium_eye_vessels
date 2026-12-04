"""A few statistics of one en face picture, by one definition for real and rendered pictures.

    median_grey, p99_grey
    zone_mean          mean grey in a disc of 80 um radius at the darkest place of the picture
                       smoothed with a Gaussian of 60 um, searched in the central half (the core of
                       the avascular zone when the fovea is in the field); zone_share_black: share
                       of its pixels at grey 0
    sharpness          mean Sobel gradient magnitude over (99th - 1st percentile of grey)
    high_frequency     share of the power spectrum (mean removed, Hann window) beyond 0.25 cycles
                       per pixel
    line_rows, line_columns   rows (columns) whose mean departs from the running median of 9
                       neighbours by more than 4 robust SD of such departures and at least 2 grey
                       levels: bright or dark lines
    banding_grey       robust SD of those departures over rows (grey levels)
    spike_rows, spike_columns   rows (columns) whose mean differs from the mean of its two neighbours
                       by more than 5 robust SD of such differences and at least 2 grey levels, counted
                       as runs (a single bright line flags itself and both neighbours): line events,
                       which anatomy does not make

Rows are averaged over the columns from 30 on and columns over the rows up to 265 (of 304; scaled
for other sizes), so that the slab icon in the lower left corner of AngioVue exports stays out.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi


def _lines(profile: np.ndarray) -> tuple[int, float]:
    departure = profile - ndi.median_filter(profile, size=9, mode="nearest")
    scale = 1.4826 * np.median(np.abs(departure - np.median(departure)))
    return int((np.abs(departure) > max(4.0 * scale, 2.0)).sum()), float(scale)


def _spikes(profile: np.ndarray) -> int:
    """Lines that stand out from both neighbours: second difference beyond 5 robust SD and 2 grey levels."""
    second = profile[1:-1] - 0.5 * (profile[:-2] + profile[2:])
    scale = 1.4826 * np.median(np.abs(second - np.median(second)))
    flagged = np.abs(second) > max(5.0 * scale, 2.0)
    return int(flagged[0]) + int((flagged[1:] & ~flagged[:-1]).sum())  # runs of flagged lines: one line raises three


def picture_statistics(picture: np.ndarray, um: float) -> dict:
    p = np.asarray(picture, float)
    n = p.shape[0]
    smooth = ndi.gaussian_filter(p, 60.0 / um)
    q = n // 4
    window = smooth[q : n - q, q : n - q]
    iy, ix = np.unravel_index(np.argmin(window), window.shape)
    yy, xx = np.mgrid[:n, :n]
    disc = (yy - (iy + q)) ** 2 + (xx - (ix + q)) ** 2 <= (80.0 / um) ** 2
    gx, gy = ndi.sobel(p, axis=1) / 8.0, ndi.sobel(p, axis=0) / 8.0
    spread = np.percentile(p, 99) - np.percentile(p, 1)
    hann = np.hanning(n)[:, None] * np.hanning(n)[None, :]
    power = np.abs(np.fft.fft2((p - p.mean()) * hann)) ** 2
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing="ij")
    radius = np.hypot(fy, fx)
    skip_columns, keep_rows = int(round(30 * n / 304)), int(round(265 * n / 304))
    rows, banding = _lines(p[:, skip_columns:].mean(axis=1))
    columns, _ = _lines(p[:keep_rows, :].mean(axis=0))
    spike_rows, spike_columns = _spikes(p[:, skip_columns:].mean(axis=1)), _spikes(p[:keep_rows, :].mean(axis=0))
    return {
        "median_grey": float(np.median(p)),
        "p99_grey": float(np.percentile(p, 99)),
        "zone_mean": float(p[disc].mean()),
        "zone_share_black": float((p[disc] == 0).mean()),
        "sharpness": float(np.hypot(gx, gy).mean() / max(spread, 1e-6)),
        "high_frequency": float(power[radius > 0.25].sum() / power.sum()),
        "line_rows": rows,
        "line_columns": columns,
        "banding_grey": banding,
        "spike_rows": spike_rows,
        "spike_columns": spike_columns,
    }


def spread(rows: list[dict]) -> dict:
    """Per statistic over pictures: median, quartiles, SD, robust SD (IQR / 1.349), mean."""
    out = {"n": len(rows)}
    for key in rows[0]:
        v = np.array([r[key] for r in rows], float)
        q1, q3 = np.percentile(v, [25, 75])
        out[key] = {"median": float(np.median(v)), "q1": float(q1), "q3": float(q3), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "robust_sd": float((q3 - q1) / 1.349), "mean": float(v.mean()), "min": float(v.min()), "max": float(v.max())}
    return out
