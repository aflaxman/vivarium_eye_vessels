"""Where the spread of the brightness of the lines lies: between lines, slowly along a line, or from
pixel to pixel.

The crests of a picture (cont_measures.crests: centre lines without a cut on brightness) are followed
as strands (cont_measures.strands: straight on through forks). For every strand of at least
LEAST_PX pixels, with b the brightness along it over the white level W (its first and last 4 pixels
left out), slow the running mean of b over WINDOW_PX pixels and m the mean of b over the strand:

  sd_fast      SD of b - slow        from pixel to pixel (speckle, beads shorter than about 40 um)
  sd_slow      SD of slow - m        along one line, over stretches of 90 um and more
  sd_between   SD of m about the mean of all strands, weighted with their length: whole lines
               that are dimmer or brighter than others
  mean         the mean of b over all strands

each over all strands ("all": the dim crests of the floor are strands too, in real and in rendered
pictures alike) and over the strands whose mean is at least LEAST_MEAN W ("lines"). Beside them
the distribution of the strand means, weighted with the length (quantiles, and the length of
strand per area whose mean lies in bands of brightness).

What the test (test_spread.py) states: beading that is white along the line leaks into sd_slow
with about a third of sd_fast, because a mean over 9 pixels of white noise is not zero; correlated
speckle leaks more. sd_slow is therefore given as it is, and beside it sd_slow_excess, the part
above the leak of a series with the lag-one correlation that the picture's own beading has
(an AR(1) series through the same running mean).
"""
from __future__ import annotations

import numpy as np

LEAST_PX = 15
WINDOW_PX = 9
LEAST_MEAN = 0.3
BANDS = ((0.0, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.5), (0.5, 0.65), (0.65, 9.0))


def ar1_leak(rho: float, window: int = WINDOW_PX) -> tuple[float, float]:
    """For a series of variance 1 and correlation rho^k at lag k: the variance of its running mean
    over `window` pixels and of the series less that mean."""
    k = np.arange(1, window)
    var_mean = (1.0 + 2.0 * ((1.0 - k / window) * rho**k).sum()) / window
    half = window // 2
    cov = (1.0 + 2.0 * (rho ** np.arange(1, half + 1)).sum()) / window
    return float(var_mean), float(1.0 - 2.0 * cov + var_mean)


def rho_from_r1(r1: float, window: int = WINDOW_PX) -> float:
    """The lag-one correlation rho of an AR(1) series whose residual from the running mean has the
    lag-one autocorrelation r1 (found by bisection; the residual's is lower than rho)."""

    def residual_r1(rho: float) -> float:
        n = 4 * window + 1
        lags = np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
        cov = rho**lags
        f = -np.ones(window) / window
        f[window // 2] += 1.0
        m = np.zeros((2, n))
        m[0, window : 2 * window] = f
        m[1, window + 1 : 2 * window + 1] = f
        c = m @ cov @ m.T
        return float(c[0, 1] / c[0, 0])

    lo, hi = 0.0, 0.95
    if r1 <= residual_r1(lo):
        return 0.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if residual_r1(mid) < r1:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _summary(means: np.ndarray, lengths: np.ndarray, fast_ss: np.ndarray, slow_ss: np.ndarray, lag1: np.ndarray) -> dict:
    total = float(lengths.sum())
    if total <= 0:
        return {"strands": 0}
    grand = float((means * lengths).sum() / total)
    var_fast = float(fast_ss.sum() / total)
    out = {
        "strands": int(len(means)),
        "pixels": int(total),
        "mean": grand,
        "sd_between": float(np.sqrt((lengths * (means - grand) ** 2).sum() / total)),
        "sd_slow": float(np.sqrt(slow_ss.sum() / total)),
        "sd_fast": float(np.sqrt(var_fast)),
    }
    if var_fast > 0:
        r1 = float(lag1.sum() / max(total - len(means), 1.0) / var_fast)
        rho = rho_from_r1(r1)
        var_mean, var_rest = ar1_leak(rho)
        leak = var_fast * var_mean / var_rest
        out["fast_r1"] = r1
        out["sd_slow_leak"] = float(np.sqrt(leak))
        out["sd_slow_excess"] = float(np.sqrt(max(out["sd_slow"] ** 2 - leak, 0.0)))
    return out


def brightness_spread(strand_list: list[np.ndarray], brightness: np.ndarray, w: float, area_mm2: float | None = None, um: float | None = None) -> dict:
    kernel = np.ones(WINDOW_PX) / WINDOW_PX
    half = WINDOW_PX // 2
    means, lengths, fast_ss, slow_ss, lag1 = [], [], [], [], []
    for path in strand_list:
        if len(path) < LEAST_PX:
            continue
        b = brightness[path[:, 0], path[:, 1]] / w
        slow = np.convolve(b, kernel, mode="same")[half:-half]
        core = b[half:-half]
        rest = core - slow
        means.append(core.mean())
        lengths.append(len(core))
        fast_ss.append(float((rest * rest).sum()))
        slow_ss.append(float(((slow - core.mean()) ** 2).sum()))
        lag1.append(float((rest[:-1] * rest[1:]).sum()))
    means, lengths, fast_ss, slow_ss, lag1 = (np.asarray(x, dtype=float) for x in (means, lengths, fast_ss, slow_ss, lag1))
    out: dict = {}
    if len(means) == 0:
        return {"spread_all_strands": 0}
    for name, pick in (("all", np.ones(len(means), dtype=bool)), ("lines", means >= LEAST_MEAN)):
        for k, v in _summary(means[pick], lengths[pick], fast_ss[pick], slow_ss[pick], lag1[pick]).items():
            out[f"spread_{name}_{k}"] = v
    order = np.argsort(means)
    cum = np.cumsum(lengths[order]) / lengths.sum()
    for q in (0.1, 0.25, 0.5, 0.75, 0.9):
        out[f"strand_mean_q{int(q * 100)}"] = float(means[order][min(np.searchsorted(cum, q), len(means) - 1)])
    for lo, hi in BANDS:
        share = float(lengths[(means >= lo) & (means < hi)].sum() / lengths.sum())
        out[f"strand_length_share_{lo:g}_{hi:g}"] = share
        if area_mm2 and um:  # pixels counted as one step each: for the comparison of pictures, not a length
            out[f"strand_mm_per_mm2_{lo:g}_{hi:g}"] = float(lengths[(means >= lo) & (means < hi)].sum() * um * 1e-3 / area_mm2)
    return out
