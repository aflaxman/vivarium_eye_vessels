"""Methods without learning (experiment 3D-2): one family of steps with numbers of its own.

From a volume in bytes to an answer in bytes, the larger the more a vessel:

1. smoothing by a Gaussian, ``sxy`` voxels in the plane and ``sz`` along depth;
2. the false signal below a vessel. A = the largest smoothed value above the voxel in its A-scan
   (``skip`` samples farther up at least), falling off over ``fade`` um (0: it does not).
   ``above`` "keep": a voxel counts where it reaches ``q`` times A (the rule of projection-
   resolved angiography, which keeps what stands out from everything above it); "subtract": q A
   is taken from it; "none". With ``local`` above 0 the share is the larger of ``q`` and ``local``
   times the share that comes through round that place, read from the scan itself;
3. ``hat``: the mean over a square of that many voxels in the plane is taken from it (0: not);
4. ``peak``: a voxel counts where it reaches that share of both neighbours in depth (0: not);
5. a filter for bright lines, "2d" in each sample or "3d" in the volume (second derivatives), or
   "8" in each sample (a matched filter in eight directions), over the scales ``scales`` (voxels
   in the plane): the answer is value^(1 - mix) x filter^mix;
6. what is known of the depths at which vessels lie: the answer is weighed by the share of vessel
   voxels in its sample over the 24 training eyes (``DEPTHS``, over its largest), to the power
   ``depth`` (0: not). A network learns as much from its training eyes;
7. ``least``: pieces of fewer voxels are taken away (0: none).

The answer is divided by six times its ``top``-th hundredth, and its root is written in bytes.
Numbers are chosen on development eyes in the physics OF THE TEST, which favours these methods over
a network that never saw it."""

from __future__ import annotations

import json
import math
import sys

import numpy as np
from scipy import fft, ndimage

DEFAULT = {"sxy": 0.8, "sz": 0.5, "above": "keep", "q": 0.7, "fade": 0.0, "skip": 1, "hat": 0,
           "peak": 0.0, "line": "none", "scales": [1.0, 1.6], "mix": 0.5, "local": 0.0, "top": 95.0, "least": 0, "depth": 0.0}  # fmt: skip
# The share of vessel voxels by sample in the training eyes 558021 to 558044, over its largest: depths().
DEPTHS = np.array([0.114, 0.729, 0.828, 0.777, 0.717, 0.780, 0.976, 0.833, 0.408, 0.235, 0.411, 0.627,
                   0.753, 0.737, 0.806, 1.000, 0.637, 0.136, 0.005, 0, 0, 0, 0, 0], dtype=np.float32)  # fmt: skip


def depths(eyes: list[int]) -> np.ndarray:
    import data

    share = np.mean([data.truth_of(e)["vessel"].mean((1, 2)) for e in eyes], axis=0)
    return share / share.max()


def largest_above(v: np.ndarray, fade_um: float, skip: int) -> np.ndarray:
    kept = math.exp(-10.0 / fade_um) if fade_um > 0 else 1.0
    run, out = np.zeros(v.shape[1:], dtype=np.float32), np.zeros_like(v)
    for s in range(skip, len(v)):
        run = np.maximum(run * kept, v[s - skip] * kept**skip)
        out[s] = run
    return out


def share_here(v: np.ndarray, above: np.ndarray, size: int = 61) -> np.ndarray:
    """How much of the largest value above comes through in the square round a voxel, sample by
    sample: a fit through 0, made again twice without what reaches 1.5 times the fit."""
    mean = lambda x: ndimage.uniform_filter(x, (1, size, size), mode="constant")
    ok, both, square = (above > 0.02).astype(np.float32), v * above, above * above
    share = mean(ok * both) / (mean(ok * square) + 1e-6)
    for _ in range(2):
        now = ok * (v < 1.5 * share * above)
        share = mean(now * both) / (mean(now * square) + 1e-6)
    return share


def lines_8(v: np.ndarray, scales: list[float]) -> np.ndarray:
    """In every sample a matched filter for a bright line in eight directions, the largest answer:
    across a line the second derivative of a Gaussian of the scale, along it a Gaussian 1.7 times
    as long."""
    best = np.zeros_like(v)
    for s in scales:
        r = math.ceil(4.25 * s)
        y, x = np.mgrid[-r : r + 1, -r : r + 1].astype(float)
        n = fft.next_fast_len(v.shape[1] + 2 * r, real=True)
        padded = fft.rfft2(np.pad(v, ((0, 0), (r, r), (r, r)), mode="symmetric"), (n, n))
        for k in range(8):
            a = math.pi * k / 8
            along, across = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
            hill = np.exp(-0.5 * (along / (1.7 * s)) ** 2 - 0.5 * (across / s) ** 2)
            line = (1 - (across / s) ** 2) * hill
            line -= hill * line.sum() / hill.sum()
            line = (line / np.abs(line).sum()).astype(np.float32)
            got = fft.irfft2(padded * fft.rfft2(line, (n, n)), (n, n))
            best = np.maximum(best, got[:, 2 * r : 2 * r + v.shape[1], 2 * r : 2 * r + v.shape[2]])
    return best.astype(np.float32)


def large_pieces(answer: np.ndarray, least: int) -> np.ndarray:
    """At 16 levels only what lies in a piece of ``least`` voxels or more."""
    out = np.zeros_like(answer)
    for level in range(60, 220, 10):
        pieces, _ = ndimage.label(answer >= level, np.ones((3, 3, 3)))
        large = np.bincount(pieces.ravel()) >= least
        large[0] = False
        out[large[pieces]] = level
    return out


def lines_2d(v: np.ndarray, scales: list[float]) -> np.ndarray:
    """In every sample minus the lower eigenvalue of the Hessian, where the other is small: the
    strength of a bright line, the largest over the scales."""
    best = np.zeros_like(v)
    for s in scales:
        xx, yy, xy = (ndimage.gaussian_filter(v, (0, s, s), order=(0, a, b)) * s * s
                      for a, b in ((0, 2), (2, 0), (1, 1)))  # fmt: skip
        mean, half = (xx + yy) / 2, np.sqrt(((xx - yy) / 2) ** 2 + xy**2)
        low, high = mean - half, mean + half
        best = np.maximum(best, np.clip(-low - np.abs(high), 0, None))
    return best


def lines_3d(v: np.ndarray, scales: list[float]) -> np.ndarray:
    """The same in the volume: of the eigenvalues of the Hessian in their order, minus the middle
    one less the size of the largest."""
    best = np.zeros_like(v)
    orders = ((2, 0, 0), (0, 2, 0), (0, 0, 2), (1, 1, 0), (1, 0, 1), (0, 1, 1))
    for s in scales:
        a, b, c, d, e, f = (ndimage.gaussian_filter(v, s, order=o) * s * s for o in orders)
        mean = (a + b + c) / 3
        a, b, c = a - mean, b - mean, c - mean
        size = np.sqrt((a * a + b * b + c * c + 2 * (d * d + e * e + f * f)) / 6) + 1e-12
        half_det = (a * (b * c - f * f) - d * (d * c - f * e) + e * (d * f - b * e)) / (2 * size**3)
        angle = np.arccos(np.clip(half_det, -1, 1)) / 3
        largest = mean + 2 * size * np.cos(angle)
        least = mean + 2 * size * np.cos(angle + 2 * np.pi / 3)
        middle = 3 * mean - largest - least
        best = np.maximum(best, np.clip(-middle - np.abs(largest), 0, None))
    return best


def answer(volume: np.ndarray, numbers: dict) -> np.ndarray:
    n = {**DEFAULT, **numbers}
    v = volume.astype(np.float32) / 255.0
    if n["sxy"] > 0 or n["sz"] > 0:
        v = ndimage.gaussian_filter(v, (n["sz"], n["sxy"], n["sxy"]))
    smooth = v
    if n["above"] != "none":
        a = largest_above(smooth, n["fade"], n["skip"])
        less = n["q"] * a
        if n["local"] > 0:
            less = np.maximum(less, n["local"] * share_here(smooth, a) * a)
        v = np.where(smooth >= less, smooth, 0) if n["above"] == "keep" else np.clip(smooth - less, 0, None)
    if n["hat"] > 0:
        v = np.clip(v - ndimage.uniform_filter(v, (1, n["hat"], n["hat"])), 0, None)
    if n["peak"] > 0:
        up, down = np.zeros_like(smooth), np.zeros_like(smooth)
        up[1:], down[:-1] = smooth[:-1], smooth[1:]
        v = np.where(smooth >= n["peak"] * np.maximum(up, down), v, 0)
    if n["line"] != "none":
        w = {"2d": lines_2d, "3d": lines_3d, "8": lines_8}[n["line"]](v, n["scales"])
        v = np.power(v, 1 - n["mix"]) * np.power(w, n["mix"])
    if n["depth"] > 0:
        v = v * (DEPTHS ** n["depth"])[:, None, None]
    top = 6 * np.percentile(v, n["top"])
    v = np.rint(255 * np.sqrt(np.clip(v / max(top, 1e-9), 0, 1))).astype(np.uint8)
    return large_pieces(v, n["least"]) if n["least"] else v


STEPS = {
    "sxy": [0.0, 0.5, 0.7, 0.9, 1.1, 1.4, 1.8], "sz": [0.0, 0.35, 0.5, 0.7, 1.0, 1.4],
    "above": ["none", "keep", "subtract"], "q": [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.15, 1.3],
    "fade": [0.0, 400.0, 150.0, 75.0, 40.0], "skip": [1, 2, 3], "hat": [0, 5, 7, 9, 13, 19],
    "peak": [0.0, 0.6, 0.75, 0.85, 0.95, 1.0], "line": ["none", "2d", "3d", "8"],
    "scales": [[0.8], [1.0], [1.2], [1.4], [1.0, 1.6], [1.3, 2.0], [0.8, 1.2, 1.8]], "mix": [0.15, 0.3, 0.5, 0.7, 0.85, 1.0],
    "local": [0.0, 0.9, 1.0, 1.1, 1.2, 1.3], "top": [99.5, 95.0, 90.0, 85.0, 80.0], "least": [0, 10, 20, 40],
    "depth": [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0],
}  # fmt: skip
STARTS = [{}, {"above": "subtract", "q": 0.5}, {"above": "none", "line": "2d"}, {"line": "2d", "peak": 0.85},
          {"above": "subtract", "line": "3d"}, {"above": "keep", "q": 0.9, "hat": 9, "peak": 0.95},
          {"above": "subtract", "q": 0.35, "local": 1.1, "peak": 0.95, "sxy": 0.5, "sz": 1.0, "line": "8", "scales": [1.2], "mix": 1.0, "top": 85.0}]  # fmt: skip


def search(ask, starts=None, turns: int = 4, say=print) -> tuple[float, dict]:
    """From every start, one number after the other is set to its best value until nothing
    changes (``turns`` rounds at most). ``ask(list of numbers) -> scores``."""
    known: dict[str, float] = {}

    def of(sets: list[dict]) -> list[float]:
        keys = [json.dumps({**DEFAULT, **s}, sort_keys=True) for s in sets]
        new = [k for k in dict.fromkeys(keys) if k not in known]
        known.update(zip(new, ask([json.loads(k) for k in new])))
        return [known[k] for k in keys]

    ends = []
    for start in STARTS if starts is None else starts:
        here = {**DEFAULT, **start}
        best = of([here])[0]
        for turn in range(turns):
            before = best
            for name, values in STEPS.items():
                sets = [{**here, name: v} for v in values]
                got = of(sets)
                i = int(np.argmax(got))
                if got[i] > best + 1e-6:
                    best, here = got[i], sets[i]
            say(f"start {start} turn {turn + 1}: {best:.4f} {here}")
            if best - before < 5e-4:
                break
        ends.append((best, here))
    say(f"{len(known)} sets of numbers were tried")
    return max(ends, key=lambda e: e[0])
