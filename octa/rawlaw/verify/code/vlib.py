"""Verification library, written independently of the colleague's code (nothing imported from it, nothing copied).

File order of tomRaw: (channel, B-scan, A-line, depth); a place is four consecutive B-scans. One place here is a
complex64 array (2, 4, NX, NZ). Lengths in um use the colleague's assumed scales (only to quote results).
"""
from __future__ import annotations

import numpy as np
from scipy import optimize, special
from scipy.ndimage import uniform_filter1d

NZ, NX, NREP, NPLACE = 300, 448, 4, 240
UM_Z, UM_X, UM_Y = 1.74, 5.35, 11.4
SPEC_CENTRE, SPEC_FWHM_AMP = -3.0, 63.0     # checked on the data in vpass1 (mean power spectrum along depth)
FULL_FLOW = 1.0 - np.pi / 4.0


# ------------------------------------------------------------------ reading and registration
def read_place(ds, y: int) -> np.ndarray:
    t = ds[:, NREP * y:NREP * y + NREP]
    return (t["real"] + 1j * t["imag"]).astype(np.complex64)


def reg_image(c: np.ndarray) -> np.ndarray:
    """Real image (NX, NZ) for the registration of one repeat c (channels, NX, NZ): logarithm of the summed
    intensity, less its moving average over 31 depth samples."""
    inten = (np.abs(c) ** 2).sum(axis=0)
    lg = np.log(inten + 1e-3 * inten.mean())
    return lg - uniform_filter1d(lg, 31, axis=1, mode="nearest")


def axial_shift(ref: np.ndarray, mov: np.ndarray, zmax: int = 12, up: int = 16) -> float:
    """dz (samples) with mov(z + dz) ~ ref(z); cross-correlation along depth, summed over the A-lines."""
    nz = ref.shape[1]
    ramp = 0.5 - 0.5 * np.cos(np.pi * (np.arange(20) + 0.5) / 20)
    w = np.ones(nz)
    w[:20], w[-20:] = ramp, ramp[::-1]
    a = (ref - ref.mean(axis=1, keepdims=True)) * w
    b = (mov - mov.mean(axis=1, keepdims=True)) * w
    cross = (np.conj(np.fft.rfft(a, axis=1)) * np.fft.rfft(b, axis=1)).sum(axis=0)
    cc = np.fft.irfft(cross, n=up * nz)
    lim = zmax * up
    idx = np.concatenate([np.arange(0, lim + 1), np.arange(up * nz - lim, up * nz)])
    j = int(idx[np.argmax(cc[idx])])
    y0, y1, y2 = cc[(j - 1) % len(cc)], cc[j], cc[(j + 1) % len(cc)]
    den = y0 - 2 * y1 + y2
    frac = 0.5 * (y0 - y2) / den if den != 0 else 0.0
    jj = j if j <= len(cc) // 2 else j - len(cc)
    return float((jj + frac) / up)


def fshift(c: np.ndarray, dz: float) -> np.ndarray:
    """c'(..., z) = c(..., z + dz): Fourier shift along the last axis (wraps at the ends)."""
    if dz == 0:
        return c
    q = np.fft.fftfreq(c.shape[-1])
    return np.fft.ifft(np.fft.fft(c, axis=-1) * np.exp(2j * np.pi * q * dz), axis=-1).astype(np.complex64)


def register(c: np.ndarray) -> tuple:
    """Align repeats 1 to 3 of a place (2, 4, NX, NZ) on repeat 0 along depth. Returns (aligned, dz[4])."""
    ref = reg_image(c[:, 0])
    out = c.copy()
    dz = np.zeros(c.shape[1])
    for r in range(1, c.shape[1]):
        dz[r] = axial_shift(ref, reg_image(c[:, r]))
        out[:, r] = fshift(c[:, r], dz[r])
    return out, dz


# ------------------------------------------------------------------ bands and estimators
def band_windows(kind: str, nz: int = NZ, centre: float = SPEC_CENTRE, fwhm_amp: float = SPEC_FWHM_AMP):
    """Amplitude windows over the FFT bins along depth.
    full: none. g4 / g11: 4 or 11 Gaussian windows, each a quarter of the spectrum wide (FWHM of the amplitude),
    centres spread evenly over the central three quarters (the layout the colleague describes, written anew).
    h4, h3, h2: 4, 3, 2 Hann windows side by side that tile 1.2 x the amplitude FWHM (my own layout; no overlap).
    gN_F: N Gaussian windows of a fraction F of the spectrum each, centres spread over (1 - F) of the FWHM."""
    q = np.fft.fftfreq(nz) * nz
    if kind == "full":
        return None
    if kind[0] == "h":
        m = int(kind[1:])
        span = 1.2 * fwhm_amp
        edges = centre + np.linspace(-span / 2, span / 2, m + 1)
        t = (q[None, :] - edges[:-1, None]) / (edges[1:, None] - edges[:-1, None])
        return np.where((t >= 0) & (t <= 1), np.sin(np.pi * np.clip(t, 0, 1)) ** 2, 0.0)
    if kind[0] == "g":
        if "_" in kind:
            m, frac = int(kind[1:].split("_")[0]), float(kind.split("_")[1])
        else:
            m, frac = int(kind[1:]), 0.25
        width = fwhm_amp * frac
        cen = centre + np.linspace(-0.5, 0.5, m) * (fwhm_amp - width) if m > 1 else np.array([centre])
        return np.exp(-0.5 * ((q[None, :] - cen[:, None]) / (width / 2.3548)) ** 2)
    raise ValueError(kind)


def band_amps(c: np.ndarray, windows) -> np.ndarray:
    """Amplitudes of the band tomograms, (M, ...) for complex c (..., NZ)."""
    if windows is None:
        return np.abs(c)[None].astype(np.float32)
    f = np.fft.fft(c, axis=-1)
    return np.stack([np.abs(np.fft.ifft(f * w, axis=-1)) for w in windows]).astype(np.float32)


def decor(a1: np.ndarray, a2: np.ndarray) -> np.ndarray:
    """Amplitude decorrelation of one pair, mean over the bands (axis 0) of 1 - 2 A1 A2 / (A1^2 + A2^2)."""
    return 1.0 - (2.0 * a1 * a2 / (a1 * a1 + a2 * a2 + 1e-30)).mean(axis=0)


def intensity_ratio(a1: np.ndarray, a2: np.ndarray) -> np.ndarray:
    i1, i2 = a1 * a1, a2 * a2
    return 1.0 - np.minimum(i1, i2) / (np.maximum(i1, i2) + 1e-30)


def amplitude_ratio(a1: np.ndarray, a2: np.ndarray) -> np.ndarray:
    return 1.0 - np.minimum(a1, a2) / (np.maximum(a1, a2) + 1e-30)


# ------------------------------------------------------------------ synthetic complex data
def white(rng, shape) -> np.ndarray:
    return (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2.0)


def instrument(field: np.ndarray, w0_px: float = 1.34, centre: float = SPEC_CENTRE, fwhm_amp: float = SPEC_FWHM_AMP) -> np.ndarray:
    """Band-limit a white field (..., NX, NZ): Gaussian amplitude spectrum along depth; across a Gaussian beam with
    field correlation exp(-d^2 / w0^2) (w0_px = 0: none). The mean power is kept."""
    nz, nx = field.shape[-1], field.shape[-2]
    q = np.fft.fftfreq(nz) * nz
    wz = np.exp(-0.5 * ((q - centre) / (fwhm_amp / 2.3548)) ** 2)
    wz /= np.sqrt((wz ** 2).mean())
    out = np.fft.ifft(np.fft.fft(field, axis=-1) * wz, axis=-1)
    if w0_px > 0:
        fx = np.fft.fftfreq(nx)
        wx = np.exp(-(np.pi * w0_px * fx) ** 2 / 2.0)      # transform of exp(-2 x^2 / w0^2)
        wx /= np.sqrt((wx ** 2).mean())
        out = np.fft.ifft(np.fft.fft(out, axis=-2) * wx[:, None], axis=-2)
    return out


def synth_place(rng, static_power: np.ndarray, moving_power: np.ndarray, noise_power: float = 1.0, nrep: int = NREP,
                dz=None, w0_px: float = 1.34, rho_static: float = 1.0) -> np.ndarray:
    """One channel of one place, (nrep, NX, NZ): scatterers that stay (power static_power; field correlation
    rho_static between neighbouring repeats) and scatterers new in each repeat (moving_power), through the
    instrument, plus noise with the instrument's spectrum along depth and independent across. dz[r]: the tissue of
    repeat r lies dz samples deeper; register() returns dz (test T5)."""
    nx, nz = static_power.shape
    s = white(rng, (nx, nz))
    out = np.empty((nrep, nx, nz), np.complex64)
    for r in range(nrep):
        if r > 0 and rho_static < 1.0:
            s = rho_static * s + np.sqrt(1.0 - rho_static ** 2) * white(rng, (nx, nz))
        f = instrument(np.sqrt(static_power) * s + np.sqrt(moving_power) * white(rng, (nx, nz)), w0_px)
        if dz is not None and dz[r] != 0:
            f = fshift(f, -dz[r])
        out[r] = f + np.sqrt(noise_power) * instrument(white(rng, (nx, nz)), 0.0)
    return out


# ------------------------------------------------------------------ statistics of a sample of looks
def describe(x: np.ndarray) -> dict:
    x = np.asarray(x, float)
    m, s = x.mean(), x.std()
    return {"n": int(x.size), "mean": float(m), "cv": float(s / m), "skew": float(((x - m) ** 3).mean() / s ** 3),
            "under_half": float((x < 0.5 * m).mean()), "under_quarter": float((x < 0.25 * m).mean())}


def weibull_shape(cv: float) -> float:
    f = lambda k: special.gamma(1 + 2 / k) / special.gamma(1 + 1 / k) ** 2 - 1 - cv * cv
    return float(optimize.brentq(f, 0.15, 80.0))


def ks_cdf(x: np.ndarray, cdf) -> float:
    xs = np.sort(np.asarray(x, float))
    n = len(xs)
    c = cdf(xs)
    return float(max(np.max(np.arange(1, n + 1) / n - c), np.max(c - np.arange(0, n) / n)))


def ks_two(x: np.ndarray, y: np.ndarray) -> float:
    xs, ys = np.sort(x), np.sort(y)
    allv = np.concatenate([xs, ys])
    return float(np.max(np.abs(np.searchsorted(xs, allv, side="right") / len(xs) - np.searchsorted(ys, allv, side="right") / len(ys))))


def law_fits(x: np.ndarray, rng, pmax: int = 3, nsim: int = 400000) -> dict:
    """KS distance of the sample to laws with the sample's mean and CV: log-normal, gamma, the mean of P Weibull
    variates (P = 1..pmax), and (no free number) the law of full-spectrum speckle 1 - 2 sqrt(t (1 - t)), t uniform.
    Also the shares under half and under a quarter of the mean that each law has."""
    x = np.asarray(x, float)
    m, cv = x.mean(), x.std() / x.mean()
    z = x / m
    out = {}
    sd = np.sqrt(np.log(1 + cv * cv))
    ln_cdf = lambda v: special.ndtr((np.log(np.maximum(v, 1e-300)) + sd * sd / 2) / sd)
    out["lognormal"] = {"ks": ks_cdf(z, ln_cdf), "under_half": float(ln_cdf(0.5)), "under_quarter": float(ln_cdf(0.25))}
    a = 1 / (cv * cv)
    g_cdf = lambda v: special.gammainc(a, a * np.maximum(v, 0))
    out["gamma"] = {"ks": ks_cdf(z, g_cdf), "under_half": float(g_cdf(0.5)), "under_quarter": float(g_cdf(0.25))}
    for p in range(1, pmax + 1):
        k = weibull_shape(min(cv * np.sqrt(p), 5.0))
        if p == 1:
            lam = 1 / special.gamma(1 + 1 / k)
            w_cdf = lambda v: 1 - np.exp(-(np.maximum(v, 0) / lam) ** k)
            out["weibull_1"] = {"ks": ks_cdf(z, w_cdf), "shape": k, "under_half": float(w_cdf(0.5)), "under_quarter": float(w_cdf(0.25))}
        else:
            sim = rng.weibull(k, (nsim, p)).mean(axis=1)
            sim /= sim.mean()
            out[f"weibull_{p}"] = {"ks": ks_two(z, sim), "shape": k, "under_half": float((sim < 0.5).mean()), "under_quarter": float((sim < 0.25).mean())}
    sp_cdf = lambda v: np.sqrt(np.clip(v, 0, 1) * (2 - np.clip(v, 0, 1)))
    out["speckle_closed_unscaled"] = {"ks": ks_cdf(x, sp_cdf)}
    return out


def n_independent(d: np.ndarray) -> float:
    """Independent values in the rows (axis 1) of d (A-scans, rows): variance of one value over the variance of the
    row mean. d must have mean zero in every column (e.g. the difference of two independent looks)."""
    return float((d ** 2).mean() / (d.mean(axis=1) ** 2).mean())


def draws_from_gain(gain: float, single: np.ndarray) -> float:
    """The number n (fractional) for which the expected largest of n independent draws from the empirical law of
    `single` is `gain` times its mean."""
    srt = np.sort(np.asarray(single, float))
    uu = (np.arange(len(srt)) + 0.5) / len(srt)
    ns = np.concatenate([np.arange(0.3, 10, 0.05), np.arange(10, 80.5, 0.5)])
    g = np.array([np.trapezoid(srt * n * uu ** (n - 1), uu) for n in ns]) / srt.mean()
    return float(np.interp(gain, g, ns))


def gain_of_law(kind: str, cv: float, n: float, rng=None, p: int = 1) -> float:
    """Expected largest of n looks of mean 1 (fractional n: the distribution function to the power n)."""
    u = (np.arange(400001) + 0.5) / 400001.0
    v = u ** (1.0 / n)
    if kind == "lognormal":
        sd = np.sqrt(np.log(1 + cv * cv))
        return float(np.mean(np.exp(sd * special.ndtri(np.clip(v, 1e-300, 1 - 1e-16)) - sd * sd / 2)))
    k = weibull_shape(cv * np.sqrt(p))
    if p == 1:
        lam = 1 / special.gamma(1 + 1 / k)
        return float(np.mean(lam * (-np.log1p(-np.clip(v, 0, 1 - 1e-16))) ** (1 / k)))
    sim = np.sort(rng.weibull(k, (1000000, p)).mean(axis=1))
    sim /= sim.mean()
    return float(np.interp(v * (len(sim) - 1), np.arange(len(sim)), sim).mean())
