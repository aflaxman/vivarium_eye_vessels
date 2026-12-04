"""Tests of nlf.py: lines of five levels (40 to 200 of a white of 200), 2 px wide at half height, in two
directions, with (a) a noise that multiplies (CV 0.25 per pixel), (b) a noise that is added (SD 12 per pixel,
on lines and ground alike, ground level 30), (c) both. Known answers: (a) SD over level 0.25 in every bin;
(b) SD 12 / 200 = 0.06 W in every bin and off the lines; (c) the root of the sum of squares.

    python test_nlf.py    prints every check, writes out/test_nlf.json
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nlf  # noqa: E402

CHECKS = []


def check(name, value, expected, tolerance):
    ok = bool(abs(value - expected) <= tolerance)
    CHECKS.append({"check": name, "value": float(value), "expected": float(expected), "tolerance": tolerance, "ok": ok})
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {value:.4f} (expected {expected:.4f} +- {tolerance})")


def picture(mult: float, add: float, seed: int = 3, size: int = 400) -> np.ndarray:
    rng = np.random.default_rng(seed)
    rr, cc = np.indices((size, size), dtype=float)
    img = np.full((size, size), 30.0 if add else 0.0)
    levels = (40.0, 70.0, 100.0, 140.0, 200.0)
    half = size // 2
    for k, pos in enumerate(np.arange(10.0, half - 10.0, 14.0)):
        level = levels[k % len(levels)]
        for across, inside in ((rr - pos, rr < half - 4), (cc - pos, rr >= half + 4)):
            img = np.maximum(img, level * np.exp(-0.5 * (across / 0.85) ** 2) * inside * (np.abs(across) <= 3) + (30.0 if add else 0.0) * 0)
    if mult:
        sd = np.sqrt(np.log(1.0 + mult**2))
        img = img * np.exp(sd * rng.standard_normal(img.shape) - 0.5 * sd * sd)
    if add:
        img = img + add * rng.standard_normal(img.shape)
    return img


def main():
    region = np.ones((400, 400), dtype=bool)
    region[:6] = region[-6:] = False
    region[:, :6] = region[:, -6:] = False
    w = 200.0
    m = nlf.measure(picture(0.25, 0.0), 10.0, region, w)
    for lo in (0.2, 0.3, 0.5, 0.65):
        if f"cv@{lo:g}" in m:
            check(f"noise that multiplies: SD over level in the bin from {lo:g} W", m[f"cv@{lo:g}"], 0.25, 0.035)
    m = nlf.measure(picture(0.0, 12.0), 10.0, region, w)
    for lo in (0.3, 0.5, 0.65):
        if f"sd@{lo:g}" in m:
            check(f"noise that is added: SD in the bin from {lo:g} W", m[f"sd@{lo:g}"], 0.06, 0.012)
    check("noise that is added: grain off the lines", m["valley_sd"], 0.06, 0.012)
    m = nlf.measure(picture(0.25, 12.0), 10.0, region, w)
    for lo in (0.3, 0.5, 0.65):
        if f"sd@{lo:g}" in m:
            level = m[f"level@{lo:g}"]
            check(f"both: SD in the bin from {lo:g} W", m[f"sd@{lo:g}"], float(np.hypot(0.06, 0.25 * level)), 0.02)
    (Path(__file__).resolve().parent.parent / "out" / "test_nlf.json").write_text(json.dumps(CHECKS, indent=1))
    bad = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS) - len(bad)} of {len(CHECKS)} checks pass")
    sys.exit(1 if bad else 0)


main()
