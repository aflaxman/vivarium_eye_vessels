"""Tests of spread.py on synthetic pictures whose answer is known.

    python test_spread.py [OUT.json]

Lines with a Gaussian cross-section (as in test_cont_measures.py), 100 um apart, 3.9 mm long:
1. every line at a level of its own, nothing else: all of the spread is between lines;
2. every line at the same level with a slow wave along it: all of the spread is slow;
3. every line at the same level with white beading: the spread is fast, and what leaks into
   "slow" is stated and taken off by sd_slow_excess;
4. all three together: each part is found again.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm
import spread as sp
import test_cont_measures as base

UM, FWHM = base.UM, base.FWHM
check, note = base.check, base.note
SHAPE = (120, 400)
ROWS = range(10, 111, 10)
W = 240.0
PEAK = 120.0  # a line of level 1 peaks at 0.5 W before the smoothing of the brightness
ALONG = np.exp(-0.5 * (np.arange(-3, 4) / 0.5) ** 2)
ALONG /= ALONG.sum()
ACROSS = float((np.exp(-0.5 * (np.arange(-3, 4) * UM / (FWHM / 2.3548)) ** 2) * ALONG).sum())


def picture(levels: np.ndarray, series: list[np.ndarray]) -> np.ndarray:
    img = np.zeros(SHAPE)
    for r0, level, x in zip(ROWS, levels, series):
        img += base.line(SHAPE, (r0, -20), (r0, SHAPE[1] + 20)) * (level * x)[None, :]
    return img * PEAK


def measured(img: np.ndarray) -> dict:
    region = np.zeros(SHAPE, dtype=bool)
    region[4:-4, 6:-6] = True
    c = cm.crests(img, UM, region, W)
    return sp.brightness_spread(cm.strands(c["crest"], c["brightness"]), c["brightness"], W)


def expected(levels: np.ndarray, series: list[np.ndarray]) -> dict:
    """The same decomposition of the series in one dimension (the brightness as the measure reads it:
    smoothed with 0.5 px along and across the line)."""
    kernel = np.ones(sp.WINDOW_PX) / sp.WINDOW_PX
    means, fast, slow, n = [], 0.0, 0.0, 0
    for level, x in zip(levels, series):
        b = (np.convolve(level * x, ALONG, mode="same") * PEAK * ACROSS / W)[6:-6]
        s = np.convolve(b, kernel, mode="same")[4:-4]
        core = b[4:-4]
        means.append(core.mean())
        fast += float(((core - s) ** 2).sum())
        slow += float(((s - core.mean()) ** 2).sum())
        n += len(core)
    means = np.array(means)
    return {"mean": float(means.mean()), "sd_between": float(means.std()), "sd_slow": float(np.sqrt(slow / n)), "sd_fast": float(np.sqrt(fast / n))}


def main() -> None:
    rng = np.random.default_rng(31)
    n = len(ROWS)
    cols = np.arange(SHAPE[1])
    flat = [np.ones(SHAPE[1]) for _ in ROWS]
    levels_spread = np.linspace(0.8, 1.6, n)  # 0.34 to 0.69 W as read
    levels_same = np.full(n, 1.2)
    wave = [1.0 + 0.3 * np.sin(2 * np.pi * (cols + 7 * k) / 60.0) for k in range(n)]
    sd = np.sqrt(np.log(1 + 0.3 * 0.3))
    white = [np.exp(sd * rng.standard_normal(SHAPE[1]) - 0.5 * sd * sd) for _ in ROWS]

    m, e = measured(picture(levels_spread, flat)), expected(levels_spread, flat)
    check("spread, lines of different levels: SD between lines", m["spread_all_sd_between"], e["sd_between"], 0.008, "W")
    check("spread, lines of different levels: SD along a line, slow", m["spread_all_sd_slow"], 0.0, 0.006, "W")
    check("spread, lines of different levels: SD from pixel to pixel", m["spread_all_sd_fast"], 0.0, 0.004, "W")
    check("spread, lines of different levels: mean brightness of the lines", m["spread_all_mean"], e["mean"], 0.01, "W")
    check("spread, lines of different levels: median of the line means", m["strand_mean_q50"], float(np.median(levels_spread)) * PEAK * ACROSS / W, 0.012, "W")
    check("spread, lines of different levels: share of the length in lines of 0.4 to 0.5 W", m["strand_length_share_0.4_0.5"], float(((levels_spread * PEAK * ACROSS / W >= 0.4) & (levels_spread * PEAK * ACROSS / W < 0.5)).mean()), 0.02)

    m, e = measured(picture(levels_same, wave)), expected(levels_same, wave)
    check("spread, a wave of 600 um along every line: SD along a line, slow", m["spread_all_sd_slow"], e["sd_slow"], 0.008, "W")
    check("spread, a wave along every line: SD between lines", m["spread_all_sd_between"], e["sd_between"], 0.008, "W")
    note("spread, a wave along every line: SD from pixel to pixel (what of the wave the running mean leaves)", m["spread_all_sd_fast"], "W")
    check("spread, a wave along every line: the slow part above the leak of the fast part", m["spread_all_sd_slow_excess"], e["sd_slow"], 0.01, "W")

    m, e = measured(picture(levels_same, white)), expected(levels_same, white)
    check("spread, white beading (CV 0.3): SD from pixel to pixel", m["spread_all_sd_fast"], e["sd_fast"], 0.006, "W")
    note("spread, white beading: SD 'slow' that is leak of the beading", m["spread_all_sd_slow"], "W")
    note("spread, white beading: that leak over the SD from pixel to pixel", m["spread_all_sd_slow"] / m["spread_all_sd_fast"])
    note("spread, white beading: the leak as the measure works it out from the lag-one correlation", m["spread_all_sd_slow_leak"], "W")
    check("spread, white beading: the slow part above the leak is small", m["spread_all_sd_slow_excess"], 0.0, 0.012, "W")
    check("spread, white beading: SD between lines is small", m["spread_all_sd_between"], 0.0, 0.012, "W")

    both = [a * b for a, b in zip(wave, white)]
    m, e = measured(picture(levels_spread, both)), expected(levels_spread, both)
    check("spread, all three together: SD between lines", m["spread_all_sd_between"], e["sd_between"], 0.012, "W")
    check("spread, all three together: SD along a line, slow", m["spread_all_sd_slow"], e["sd_slow"], 0.012, "W")
    check("spread, all three together: SD from pixel to pixel", m["spread_all_sd_fast"], e["sd_fast"], 0.008, "W")
    one = expected(levels_spread, [w_ for w_ in wave])
    check("spread, all three together: the slow part above the leak is the wave's", m["spread_all_sd_slow_excess"], one["sd_slow"], 0.015, "W")

    for rho in (0.0, 0.3, 0.6):
        var_mean, var_rest = sp.ar1_leak(rho)
        z = rng.standard_normal(400000)
        x = np.empty_like(z)
        x[0] = z[0]
        for i in range(1, len(z)):
            x[i] = rho * x[i - 1] + np.sqrt(1 - rho * rho) * z[i]
        s = np.convolve(x, np.ones(9) / 9, mode="same")[4:-4]
        rest = x[4:-4] - s
        check(f"leak of a series with correlation {rho} at one pixel: variance of its running mean", var_mean, float(s.var()), 0.01)
        check(f"the same: variance of the series less its running mean", var_rest, float(rest.var()), 0.012)
        r1 = float((rest[:-1] * rest[1:]).mean() / rest.var())
        check(f"the same: the correlation found again from the residual's", sp.rho_from_r1(r1), rho, 0.02)

    passed = sum(1 for r in base.RESULTS if r.get("pass"))
    total = sum(1 for r in base.RESULTS if "pass" in r)
    print(f"{passed} of {total} checks pass; {sum(1 for r in base.RESULTS if r.get('note'))} notes")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(base.RESULTS, indent=1) + "\n")
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
