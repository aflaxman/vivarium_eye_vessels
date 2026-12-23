"""The ground of a picture in second order: its correlation with itself at a distance, and its spectrum.

    python rho.py [--vessels] NAME=PICTURE [...]

Greys brought to one reference on the tissue; the dark centre (0.45 mm about it) and, but with
--vessels, the larger vessels are left out. Rows: correlation at 10, 14, 20, 25, 30, 35, 40, 45, 50,
60, 70, 85, 100, 130, 160 um in any direction; and the share of the power by wavelength.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from greys2 import at_the_tissue, outside  # noqa: E402
from make_tiles import grey  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402

LAGS = (1.0, 1.4, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0, 8.5, 10.0, 13.0, 16.0)
WAVES = (20, 24, 28, 32, 36, 40, 45, 50, 56, 63, 72, 85, 100, 130, 200, 400)


def vessels_of(picture: np.ndarray) -> np.ndarray:
    broad = ndimage.gaussian_filter(picture, 2.0)
    vessel = broad > np.quantile(broad, 0.90)
    size = ndimage.label(vessel)[0]
    counts = np.bincount(size.ravel())
    return ndimage.binary_dilation(vessel & (counts[size] >= 80), iterations=1)


def look_of(raw: np.ndarray, picture: np.ndarray, barred, leave: bool) -> np.ndarray:
    look = outside(raw)
    if barred is not None:
        x0, y0, x1, y1 = barred
        look[y0:y1, x0:x1] = False
    if leave:
        look &= ~vessels_of(picture)
    look[:3], look[-3:], look[:, :3], look[:, -3:] = False, False, False, False
    return look


def rho(picture: np.ndarray, look: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Masked correlation in the plane, by the Fourier plane, then its mean over directions."""
    shape = tuple(2 * n for n in picture.shape)
    m = look.astype(float)
    v = np.where(look, picture - picture[look].mean(), 0.0)
    fm, fv = np.fft.fft2(m, shape), np.fft.fft2(v, shape)
    pairs = np.fft.ifft2(np.abs(fm) ** 2).real
    both = np.fft.ifft2(np.abs(fv) ** 2).real
    c = np.where(pairs > 50, both / np.maximum(pairs, 1), 0.0)
    c = np.fft.fftshift(c / c[0, 0])
    mid = np.array(shape) // 2
    turn = np.arange(0, np.pi, np.pi / 36)
    out = []
    for d in LAGS:
        out.append(ndimage.map_coordinates(c, [mid[0] + d * np.sin(turn), mid[1] + d * np.cos(turn)], order=1).mean())
    # the spectrum: transform of the correlation under a window of 40 pixels
    r = 40
    part = c[mid[0] - r : mid[0] + r, mid[1] - r : mid[1] + r]
    yy, xx = np.mgrid[-r:r, -r:r]
    part = part * np.clip(0.5 * (1 + np.cos(np.pi * np.minimum(np.hypot(yy, xx) / r, 1.0))), 0, 1)
    power = np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(part)).real)
    f = np.hypot(yy, xx) / (2 * r)
    wave = np.where(f > 0, 10.0 / np.maximum(f, 1e-9), 1e9)
    total = power[f > 0].sum()
    shares = [power[(wave >= a) & (wave < b)].sum() / total for a, b in zip(WAVES[:-1], WAVES[1:])]
    return np.array(out), np.array(shares)


def main() -> None:
    given = sys.argv[1:]
    leave = "--vessels" not in given
    given = [g for g in given if g != "--vessels"]
    reference = grey(str(REAL / "terheyden.png"))
    rows = []
    for n, (p, b) in PICTURES.items():
        raw = grey(str(p))
        picture = at_the_tissue(raw, reference).astype(float) / 255.0
        rows.append(("print " + n, *rho(picture, look_of(raw, picture, b, leave))))
    real = [np.array([r[k] for r in rows]) for k in (1, 2)]
    for g in given:
        name, path = g.split("=", 1)
        raw = grey(path)
        picture = at_the_tissue(raw, reference).astype(float) / 255.0
        rows.append((name, *rho(picture, look_of(raw, picture, None, leave))))
    print(f"{'correlation at um':20s}" + "".join(f"{10 * d:7.0f}" for d in LAGS))
    for name, a, _ in rows[:5]:
        print(f"{name:20s}" + "".join(f"{v:7.3f}" for v in a))
    print(f"{'  mean of prints':20s}" + "".join(f"{v:7.3f}" for v in real[0].mean(0)))
    print(f"{'  their spread':20s}" + "".join(f"{v:7.3f}" for v in real[0].std(0, ddof=1)))
    for name, a, _ in rows[5:]:
        print(f"{name:20s}" + "".join(f"{v:7.3f}" for v in a))
    print(f"\n{'power by wave, %':20s}" + "".join(f"{a:4d}-{b:<3d}"[:8].rjust(8) for a, b in zip(WAVES[:-1], WAVES[1:])))
    for name, _, s in rows[:5]:
        print(f"{name:20s}" + "".join(f"{100 * v:8.1f}" for v in s))
    print(f"{'  mean of prints':20s}" + "".join(f"{100 * v:8.1f}" for v in real[1].mean(0)))
    print(f"{'  their spread':20s}" + "".join(f"{100 * v:8.1f}" for v in real[1].std(0, ddof=1)))
    for name, _, s in rows[5:]:
        print(f"{name:20s}" + "".join(f"{100 * v:8.1f}" for v in s))


if __name__ == "__main__":
    main()
