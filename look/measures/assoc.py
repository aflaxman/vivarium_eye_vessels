"""How the lines of a picture lie to each other: a wide set of numbers held against the prints.

For every place with a line: how much line, and in which direction, lies at a distance along it
and across it. Three such maps: fine lines about fine lines, wide vessels about wide vessels, fine
lines about wide vessels. With them the correlation of the ground at a distance, the greys of three
bands and how bright a line stays along its way. Greys of one print on the tissue; the dark centre
with 0.45 mm about it is left out.

    python assoc.py [--table] NAME=PICTURE [...]

A number is held against the mean of the four prints of one device in units of a spread: that
between five prints and that within them, pooled over like numbers. The columns are the root of the
mean square of such numbers by group ("floor": each print against the other three).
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

FINE, WIDE = 1.3, 2.8
TURNS = 12
RADII = (2.0, 3.0, 4.0, 5.0, 6.5, 8.5, 11.0, 15.0, 20.0)
AZIMUTHS = tuple(range(0, 91, 15))
LAGS = (1.0, 1.4, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0, 8.5, 10.0, 13.0, 16.0)


def bank(shape: tuple[int, int], s: float) -> np.ndarray:
    """Even filters for bright lines, longer along the line, in the Fourier plane."""
    fy, fx = np.meshgrid(np.fft.fftfreq(shape[0]), np.fft.fftfreq(shape[1]), indexing="ij")
    rows = []
    for k in range(TURNS):
        t = np.pi * k / TURNS
        u, v = fx * np.cos(t) + fy * np.sin(t), -fx * np.sin(t) + fy * np.cos(t)
        rows.append(np.exp(-2 * np.pi**2 * ((2.0 * s * u) ** 2 + (s * v) ** 2)) * (2 * np.pi * v * s) ** 2)
    return np.array(rows)


def lines_of(picture: np.ndarray, s: float, look: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """How much line there is (over its mean) and its direction (number of the turn)."""
    r = np.fft.ifft2(np.fft.fft2(picture)[None] * bank(picture.shape, s)).real
    best = r.argmax(axis=0)
    top = np.maximum(r.max(axis=0), 0.0)
    # only what stands out across the line: a crest, thinned to about one pixel and a half
    t = np.pi * best / TURNS
    yy, xx = np.mgrid[: picture.shape[0], : picture.shape[1]]
    nx, ny = -np.sin(t), np.cos(t)
    step = 0.9 * s
    a = ndimage.map_coordinates(top, [yy + step * ny, xx + step * nx], order=1, mode="nearest")
    b = ndimage.map_coordinates(top, [yy - step * ny, xx - step * nx], order=1, mode="nearest")
    w = np.where((top >= a) & (top >= b), top, 0.0)
    low = np.quantile(top[look], 0.35)
    w = np.where(top > low, w, 0.0)
    return w / max(w[look].mean(), 1e-9), best


def about(w1: np.ndarray, k1: np.ndarray, w2: np.ndarray, k2: np.ndarray, look: np.ndarray) -> np.ndarray:
    """For the lines of the first set, how much line of the second lies at (radius, azimuth) in the
    frame of the line, and how much of it has the same direction."""
    soft = ndimage.uniform_filter(np.where(look, w2, 0.0), 3)
    c2 = ndimage.uniform_filter(np.where(look, w2 * np.cos(2 * np.pi * k2 / TURNS), 0.0), 3)
    s2 = ndimage.uniform_filter(np.where(look, w2 * np.sin(2 * np.pi * k2 / TURNS), 0.0), 3)
    there = ndimage.uniform_filter(look.astype(float), 3)
    pad = int(np.ceil(max(RADII))) + 1
    soft, c2, s2, there = (np.pad(a, pad) for a in (soft, c2, s2, there))
    out = np.zeros((len(RADII), len(AZIMUTHS), 2))
    norm = np.zeros((len(RADII), len(AZIMUTHS)))
    for k in range(TURNS):
        rows, cols = np.nonzero(look & (k1 == k) & (w1 > 0))
        if not len(rows):
            continue
        w = w1[rows, cols]
        t = np.pi * k / TURNS
        for i, r in enumerate(RADII):
            for j, az in enumerate(AZIMUTHS):
                signs = {(1, 1), (1, -1), (-1, 1), (-1, -1)}
                if az == 0:
                    signs = {(1, 1), (-1, 1)}
                if az == 90:
                    signs = {(1, 1), (1, -1)}
                for sa, sb in signs:
                    along, across = sa * r * np.cos(np.radians(az)), sb * r * np.sin(np.radians(az))
                    dx = along * np.cos(t) - across * np.sin(t)
                    dy = along * np.sin(t) + across * np.cos(t)
                    rr, cc = rows + int(np.rint(dy)) + pad, cols + int(np.rint(dx)) + pad
                    n = 1.0 / len(signs)
                    out[i, j, 0] += n * (w * soft[rr, cc]).sum()
                    out[i, j, 1] += n * (w * (c2[rr, cc] * np.cos(2 * t) + s2[rr, cc] * np.sin(2 * t))).sum()
                    norm[i, j] += n * (w * there[rr, cc]).sum()
    return out / np.maximum(norm, 1e-9)[..., None]


def correlation(picture: np.ndarray, look: np.ndarray) -> np.ndarray:
    shape = tuple(2 * n for n in picture.shape)
    v = np.where(look, picture - picture[look].mean(), 0.0)
    fm, fv = np.fft.fft2(look.astype(float), shape), np.fft.fft2(v, shape)
    pairs, both = np.fft.ifft2(np.abs(fm) ** 2).real, np.fft.ifft2(np.abs(fv) ** 2).real
    c = np.fft.fftshift(np.where(pairs > 50, both / np.maximum(pairs, 1), 0.0) / (both[0, 0] / pairs[0, 0]))
    mid, turn = np.array(shape) // 2, np.arange(0, np.pi, np.pi / 36)
    return np.array([
        ndimage.map_coordinates(c, [mid[0] + d * np.sin(turn), mid[1] + d * np.cos(turn)], order=1).mean() for d in LAGS
    ])


def numbers(raw: np.ndarray, reference: np.ndarray, barred, part: np.ndarray | None = None) -> dict[str, np.ndarray]:
    picture = at_the_tissue(raw, reference).astype(float) / 255.0
    look = outside(raw)
    if barred is not None:
        x0, y0, x1, y1 = barred
        look[y0:y1, x0:x1] = False
    look[:3], look[-3:], look[:, :3], look[:, -3:] = False, False, False, False
    if part is not None:
        look &= part
    wf, kf = lines_of(picture, FINE, look)
    ww, kw = lines_of(picture, WIDE, look)
    strong = np.where(ww > np.quantile(ww[look & (ww > 0)], 0.60), ww, 0.0)  # the wide vessels
    out = {}
    for name, one in (("fine-fine", about(wf, kf, wf, kf, look)), ("wide-wide", about(strong, kw, strong, kw, look)),
                      ("wide-fine", about(strong, kw, wf, kf, look))):
        out[name + " much"], out[name + " same"] = one[..., 0], one[..., 1]
    out["correlation"] = correlation(picture, look)
    # greys of bands
    rows = []
    for a, b in ((0.0, 1.2), (1.2, 2.4), (2.4, 4.8), (4.8, 9.6)):
        band = (picture if a == 0 else ndimage.gaussian_filter(picture, a)) - ndimage.gaussian_filter(picture, b)
        v = band[look]
        rows.append([v.std(), ((v - v.mean()) ** 3).mean() / v.std() ** 3, ((v - v.mean()) ** 4).mean() / v.std() ** 4 - 3.0,
                     *np.quantile(v / v.std(), (0.05, 0.25, 0.5, 0.75, 0.95))])
    out["bands"] = np.array(rows)
    # brightness along a line against that at its place
    soft = ndimage.gaussian_filter(picture, 0.6)
    rows_, cols_ = np.nonzero(look & (wf > 0))
    t = np.pi * kf[rows_, cols_] / TURNS
    here = soft[rows_, cols_]
    along = []
    for d in (2.0, 3.0, 4.0, 6.0, 8.0, 11.0):
        v = 0.5 * sum(
            ndimage.map_coordinates(soft, [rows_ + s * d * np.sin(t), cols_ + s * d * np.cos(t)], order=1, mode="nearest") for s in (1, -1)
        )
        along += [np.corrcoef(here, v)[0, 1], v[here > np.quantile(here, 0.7)].mean(), v[here < np.quantile(here, 0.3)].mean()]
    out["along"] = np.array(along).reshape(-1, 3)
    return out


class Prints:
    def __init__(self) -> None:
        self.reference = grey(str(REAL / "terheyden.png"))
        self.of, within = {}, []
        for n, (p, b) in PICTURES.items():
            raw = grey(str(p))
            self.of[n] = numbers(raw, self.reference, b)
            h, w = raw.shape
            if n == "kawai":
                continue
            yy, xx = np.mgrid[:h, :w]
            quarters = [numbers(raw, self.reference, b, (yy < h / 2) == up and True if False else ((yy < h / 2) == up) & ((xx < w / 2) == left))
                        for up in (True, False) for left in (True, False)]
            within.append({k: np.var([q[k] for q in quarters], axis=0, ddof=1) / 4.0 for k in quarters[0]})
        self.names = [n for n in self.of if n != "kawai"]
        self.mean = {k: np.mean([self.of[n][k] for n in self.names], axis=0) for k in self.of[self.names[0]]}
        self.sd = {}
        for k in self.mean:
            between = np.var([self.of[n][k] for n in self.names], axis=0, ddof=1)
            inside = np.mean([w[k] for w in within], axis=0)
            v = np.maximum(between, inside)
            if v.ndim == 2 and "much" in k or "same" in k:
                v = 0.5 * v + 0.5 * v.mean(axis=1, keepdims=True)
            self.sd[k] = np.sqrt(v + 1e-12)

    def away(self, one: dict[str, np.ndarray], mean: dict[str, np.ndarray] | None = None) -> dict[str, np.ndarray]:
        mean = mean or self.mean
        return {k: (one[k] - mean[k]) / self.sd[k] for k in mean}

    def groups(self, one: dict[str, np.ndarray], mean: dict[str, np.ndarray] | None = None) -> dict[str, float]:
        """Root mean square by group, a single number counting at most as 8 spreads."""
        return {k: float(np.sqrt((np.clip(z, -8, 8) ** 2).mean())) for k, z in self.away(one, mean).items()}

    def of_path(self, path: str) -> dict[str, np.ndarray]:
        return numbers(grey(path), self.reference, None)


def main() -> None:
    given = sys.argv[1:]
    table = "--table" in given
    given = [g for g in given if g != "--table"]
    prints = Prints()
    names = list(prints.mean)
    print(f"{'':16s}" + "".join(f"{n[:15]:>16s}" for n in names) + f"{'all':>8s}")

    def line(name: str, g: dict[str, float]) -> None:
        print(f"{name:16s}" + "".join(f"{g[n]:16.2f}" for n in names) + f"{np.mean([g[n] for n in names]):8.2f}")

    for n in prints.names:
        rest = {k: np.mean([prints.of[m][k] for m in prints.names if m != n], axis=0) for k in names}
        line("floor " + n, prints.groups(prints.of[n], rest))
    line("kawai", prints.groups(prints.of["kawai"]))
    sums: dict[str, list] = {}
    for g in given:
        name, path = g.split("=", 1)
        one = prints.of_path(path)
        sums.setdefault(name, []).append(one)
        line(name, prints.groups(one))
    if table:
        for name, some in sums.items():
            mean = {k: np.mean([s[k] for s in some], axis=0) for k in names}
            z = prints.away(mean)
            for k in names:
                print(f"\n{name}: {k}")
                with np.printoptions(precision=1, suppress=True, linewidth=170):
                    print(z[k])


if __name__ == "__main__":
    main()
