"""Grain that is drawn out along a direction of its own: the largest, over directions, of white noise under a long thin Gaussian; ranked to normal numbers."""
import numpy as np
from scipy import ndimage as nd
from scipy.special import ndtri


def oriented(noise, long, short, turns=8, aspect=1.0):
    """``noise`` under the Gaussian of ``long`` and ``short`` (px) at each of ``turns`` directions: the largest, every direction with unit spread. ``aspect``: along rows over along columns."""
    n, m = noise.shape; fy, fx = np.fft.fftfreq(n)[:, None] * 2 * np.pi, np.fft.rfftfreq(m)[None, :] * 2 * np.pi; F = np.fft.rfft2(noise); best = np.full(noise.shape, -np.inf)
    for k in range(turns):
        a = np.pi * k / turns; u, v = (fx * np.cos(a) + fy * np.sin(a)), (-fx * np.sin(a) + fy * np.cos(a)); g = np.fft.irfft2(F * np.exp(-0.5 * ((long * u) ** 2 + (short * v) ** 2)), noise.shape); best = np.maximum(best, g / g.std())
    return best


def ranked(x):
    r = np.empty(x.size); r[np.argsort(x, axis=None, kind="stable")] = np.arange(x.size); return ndtri((r.reshape(x.shape) + 0.5) / x.size)
