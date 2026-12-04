"""Reading, registration, bulk phase, split spectrum, estimators and a synthetic complex place.

Written for the raw-volume experiment; nothing is imported from the authors' code (their MATLAB was read as
text for the axes and the protocol). File order of `tomRaw`: (channel, B-scan, A-line, depth); a "place" is
four consecutive B-scans (repeats). Arrays of one place here: complex64 (2, 4, NX, NZ).
"""
from __future__ import annotations

import numpy as np

NZ, NX, NREP, NPLACE = 300, 448, 4, 240
NOISE_ROWS = slice(0, 25)          # rows above the retina in every B-scan (checked in q0)
SPEC_FWHM_AMP = 63.0               # width of the spectrum along depth at a quarter of its peak power (FWHM of the
                                   # amplitude), in FFT bins of 300 samples; measured in q0_stage1_stats (62 and 64)
SPEC_CENTRE = -3.0                 # centre of that spectrum, FFT bins (1 % and 99 % of the power at -45 and +39)
PAIRS = ((0, 1), (1, 2), (2, 3))   # neighbouring repeats


def read_place(ds, y: int) -> np.ndarray:
    t = ds[:, NREP * y:NREP * y + NREP]
    return (t["real"] + 1j * t["imag"]).astype(np.complex64)


# ---------------------------------------------------------------- registration of the repeats of a place
def shift_estimate(ref: np.ndarray, mov: np.ndarray, zmax: int = 8, xmax: int = 2, up: int = 16) -> tuple:
    """Shift (dz, dx, dx_sub, peak) such that mov(x + dx, z + dz) matches ref(x, z). ref, mov: real images
    (NX, NZ), here the logarithm of the intensity. The correlation is taken along depth by FFT, `up` times
    oversampled, for the lateral shifts -xmax..xmax; a parabola refines both."""
    a = ref - ref.mean()
    b = mov - mov.mean()
    fa, fb = np.fft.rfft(a, axis=1), np.fft.rfft(b, axis=1)
    nz = a.shape[1]
    best = None
    curves = {}
    for dx in range(-xmax, xmax + 1):
        if dx >= 0:
            cross = (np.conj(fa[:a.shape[0] - dx]) * fb[dx:]).sum(axis=0)
            n = a.shape[0] - dx
        else:
            cross = (np.conj(fa[-dx:]) * fb[:a.shape[0] + dx]).sum(axis=0)
            n = a.shape[0] + dx
        c = np.fft.irfft(cross, n=up * nz) * up / n            # correlation at dz = j / up
        curves[dx] = c
        lim = zmax * up
        idx = np.concatenate([np.arange(0, lim + 1), np.arange(up * nz - lim, up * nz)])
        j = idx[np.argmax(c[idx])]
        if best is None or c[j] > best[0]:
            best = (c[j], dx, j)
    peak, dx, j = best
    c = curves[dx]
    m, p0, p1 = c[(j - 1) % len(c)], c[j], c[(j + 1) % len(c)]
    frac = 0.5 * (m - p1) / (m - 2 * p0 + p1) if (m - 2 * p0 + p1) != 0 else 0.0
    jz = j if j <= len(c) // 2 else j - len(c)
    dz = (jz + frac) / up
    dx_sub = float(dx)
    if -xmax < dx < xmax:
        l, r = curves[dx - 1][j], curves[dx + 1][j]
        den = l - 2 * p0 + r
        if den != 0:
            dx_sub = dx + 0.5 * (l - r) / den
    norm = np.sqrt((a * a).sum() * (b * b).sum()) / a.shape[0]
    return float(dz), int(dx), float(dx_sub), float(peak / norm) if norm > 0 else 0.0


def shift_apply(c: np.ndarray, dz: float, dx: int) -> np.ndarray:
    """c'(x, z) = c(x + dx, z + dz) for c of shape (..., NX, NZ): whole A-lines across (wrapped), a Fourier
    shift along depth (wrapped; the top rows are noise)."""
    out = c
    if dx:
        out = np.roll(out, -dx, axis=-2)
    if dz:
        q = np.fft.fftfreq(c.shape[-1])
        out = np.fft.ifft(np.fft.fft(out, axis=-1) * np.exp(2j * np.pi * q * dz), axis=-1)
    return out.astype(np.complex64)


def log_image(t: np.ndarray, rows: slice = slice(None), taper: int = 24) -> np.ndarray:
    """Logarithm of the intensity summed over the channels, t (2, NX, NZ), with the layers taken out (a box
    mean of 5 A-lines x 21 depth samples is subtracted) and the ends along depth tapered to zero. What is left
    is the speckle, which carries the shift; without this the step between the last and the first row, which
    does not move with the tissue, pulls the estimate towards zero (test T4: 0.37 read as 0.28)."""
    from scipy.ndimage import uniform_filter
    im = np.log((np.abs(t) ** 2).sum(axis=0)[:, rows])
    im = im - uniform_filter(im, (5, 21), mode="nearest")
    w = np.ones(im.shape[1])
    ramp = 0.5 - 0.5 * np.cos(np.pi * (np.arange(taper) + 0.5) / taper)
    w[:taper], w[-taper:] = ramp, ramp[::-1]
    return im * w[None, :]


def register_place(t: np.ndarray, rows: slice = slice(30, 300)) -> tuple:
    """Align repeats 1..3 to repeat 0. Returns the aligned place and the shifts (3, 4): dz, dx, dx_sub, peak."""
    ref = log_image(t[:, 0], rows)
    out = t.copy()
    shifts = np.zeros((NREP - 1, 4))
    for r in range(1, t.shape[1]):
        dz, dx, dxs, peak = shift_estimate(ref, log_image(t[:, r], rows))
        shifts[r - 1] = dz, dx, dxs, peak
        out[:, r] = shift_apply(t[:, r], dz, dx)
    return out, shifts


# ---------------------------------------------------------------- bulk phase between two repeats, per A-line
def bulk_phase(a: np.ndarray, b: np.ndarray, noise: float = 0.0, lag: int = 4, refine: int = 3, cap: float = 6.0, zmax=None) -> tuple:
    """Offset and slope (per depth sample) of the phase of b against a, per A-line: b ~ a exp(i (off + slope z)).
    a, b: (channels, NX, NZ); noise: summed noise power of the channels. p = sum over channels of b conj(a).
    Weights: |p| capped at `cap` times the noise, so that every voxel well above the noise counts alike. With
    weights |p| the thin bright outer band alone sets the slope, and 150 samples above it the phase is then
    wrong by a radian (found on the avascular core, test T5). First the slope as the peak of the transform of
    the capped p along depth and the offset from its sum; then a weighted straight-line fit of the remaining
    phase, voxels beyond 1.5 rad left out (moving blood). `lag` is no longer used."""
    p = (b * np.conj(a)).sum(axis=0)
    mag = np.abs(p)
    w0 = np.minimum(mag, cap * noise) if noise > 0 else mag
    if zmax is not None:
        # rows below zmax[x] are left out: under the pigment epithelium lies the choroid, bright and all flow, and
        # its random phases spoil the fit where the retina is thin (the avascular core; test T5)
        w0 = w0 * (np.arange(p.shape[1])[None, :] <= np.asarray(zmax)[:, None])
    pc = p * (w0 / np.maximum(mag, 1e-30))
    # the slope that makes the sum of pc exp(-i slope z) largest: the peak of the transform of pc along depth
    # (zero padded to 2048: steps of 0.003 rad per sample, then a parabola), searched within +-0.5 rad per sample.
    # (Lag products along depth, tried first, are too noisy where the retina is thin and dim: test T5.)
    nfft = 2048
    spec = np.fft.fft(pc, n=nfft, axis=1)
    freq = np.fft.fftfreq(nfft) * 2 * np.pi
    allowed = np.abs(freq) <= 0.5
    mag2 = np.where(allowed[None, :], np.abs(spec), 0.0)
    k = np.argmax(mag2, axis=1)
    rows = np.arange(p.shape[0])
    m_, p0, p1 = mag2[rows, (k - 1) % nfft], mag2[rows, k], mag2[rows, (k + 1) % nfft]
    den = m_ - 2 * p0 + p1
    frac = np.where(den != 0, 0.5 * (m_ - p1) / np.where(den != 0, den, 1.0), 0.0)
    slope = freq[k] + frac * (2 * np.pi / nfft)
    z = np.arange(p.shape[1], dtype=float)
    off = np.angle((pc * np.exp(-1j * slope[:, None] * z[None, :])).sum(axis=1))
    for _ in range(refine):
        r = pc * np.exp(-1j * (off[:, None] + slope[:, None] * z[None, :]))
        phi = np.angle(r)
        w = np.abs(r) * (np.abs(phi) < 1.5)
        sw, swz, swzz = w.sum(axis=1), (w * z).sum(axis=1), (w * z * z).sum(axis=1)
        swp, swzp = (w * phi).sum(axis=1), (w * z * phi).sum(axis=1)
        det = sw * swzz - swz * swz
        good = det > 0
        d_slope = np.where(good, (sw * swzp - swz * swp) / np.where(good, det, 1.0), 0.0)
        d_off = np.where(good, (swzz * swp - swz * swzp) / np.where(good, det, 1.0), 0.0)
        off, slope = off + d_off, slope + d_slope
    return off, slope


def phase_align(t: np.ndarray, noise: float = 0.0, zmax=None) -> tuple:
    """Remove the bulk phase of repeats 1..3 against repeat 0, step by step (each against the repeat before,
    already corrected). noise: summed noise power of the channels; zmax: per A-line the last row used. Returns the place and (3, 2, NX): offset and
    slope of each step."""
    out = t.copy()
    z = np.arange(t.shape[-1])
    par = np.zeros((t.shape[1] - 1, 2, t.shape[2]))
    for r in range(1, t.shape[1]):
        off, slope = bulk_phase(out[:, r - 1], out[:, r], noise, zmax=zmax)
        par[r - 1] = off, slope
        out[:, r] = out[:, r] * np.exp(-1j * (off[:, None] + slope[:, None] * z[None, :])).astype(np.complex64)
    return out, par


# ---------------------------------------------------------------- split spectrum
def band_filters(m: int, nz: int = NZ, fwhm_full: float = SPEC_FWHM_AMP, centre: float = SPEC_CENTRE) -> np.ndarray:
    """m Gaussian amplitude filters over the FFT bins along depth, each a quarter of the spectrum wide (FWHM of
    the amplitude), centres evenly over the central three quarters of the FWHM of the spectrum: 4 bands stand
    side by side (centres one band width apart), 11 overlap. m = 1: no filter."""
    if m == 1:
        return np.ones((1, nz))
    q = np.fft.fftfreq(nz) * nz
    width = fwhm_full / 4.0
    centres = centre + np.linspace(-1.5 * width, 1.5 * width, m)
    s = width / 2.3548
    return np.exp(-0.5 * ((q[None, :] - centres[:, None]) / s) ** 2)


def split(c: np.ndarray, filters: np.ndarray) -> np.ndarray:
    """Amplitudes of the band tomograms: (M, ...) for c (..., NZ)."""
    if filters.shape[0] == 1 and np.all(filters == 1):
        return np.abs(c)[None]
    f = np.fft.fft(c, axis=-1)
    out = np.empty((filters.shape[0],) + c.shape, np.float32)
    for i, w in enumerate(filters):
        out[i] = np.abs(np.fft.ifft(f * w, axis=-1))
    return out


# ---------------------------------------------------------------- estimators of one pair of repeats
def amp_decorrelation(a1: np.ndarray, a2: np.ndarray) -> np.ndarray:
    """Split-spectrum amplitude decorrelation of one pair: 1 - mean over the bands (axis 0) of
    2 A1 A2 / (A1^2 + A2^2). a1, a2: (M, ...) amplitudes."""
    return 1.0 - (2.0 * a1 * a2 / (a1 * a1 + a2 * a2 + 1e-30)).mean(axis=0)


def amp_ratio(a1: np.ndarray, a2: np.ndarray) -> np.ndarray:
    """u = min(A1, A2) / max(A1, A2) of one band: the one number from which the full-spectrum amplitude
    decorrelation (1 - 2u / (1 + u^2)) and the intensity ratio estimate (1 - u^2) follow."""
    return np.minimum(a1, a2) / (np.maximum(a1, a2) + 1e-30)


def d_from_u(u: np.ndarray) -> np.ndarray:
    return 1.0 - 2.0 * u / (1.0 + u * u)


def ratio_from_u(u: np.ndarray) -> np.ndarray:
    return 1.0 - u * u


def complex_difference(c1: np.ndarray, c2: np.ndarray) -> np.ndarray:
    """|C2 - C1| after the bulk phase has been removed (unnormalised, as optical microangiography takes it)."""
    return np.abs(c2 - c1)


def complex_decorrelation(c1: np.ndarray, c2: np.ndarray) -> np.ndarray:
    """|C2 - C1|^2 / (|C1|^2 + |C2|^2): 0 for equal fields, 1 on average for independent ones."""
    return np.abs(c2 - c1) ** 2 / (np.abs(c1) ** 2 + np.abs(c2) ** 2 + 1e-30)


# ---------------------------------------------------------------- speckle size
def complex_autocorr(c: np.ndarray, mask: np.ndarray, axis: int, lags, noise_power: float = 0.0) -> np.ndarray:
    """|sum c(r) conj(c(r + k))| / sum |c|^2 over the voxels where the mask holds at both ends; the noise
    power is taken off the denominator (noise is white, so it is in lag 0 only)."""
    out = []
    for k in lags:
        sl0 = [slice(None)] * c.ndim; sl1 = [slice(None)] * c.ndim
        sl0[axis] = slice(0, c.shape[axis] - k); sl1[axis] = slice(k, None)
        a, b = c[tuple(sl0)], c[tuple(sl1)]
        m = mask[tuple(sl0)] & mask[tuple(sl1)]
        num = np.abs((a * np.conj(b))[m].sum())
        den = np.sqrt(((np.abs(a) ** 2)[m].sum() - noise_power * m.sum()) * ((np.abs(b) ** 2)[m].sum() - noise_power * m.sum()))
        out.append(num / den)
    return np.array(out)


def fwhm_of_decay(lags, g, level: float = 0.5) -> float:
    """Full width at `level` of a symmetric correlation given at lags >= 0 (g(0) = 1 is added)."""
    lags = np.concatenate([[0.0], np.asarray(lags, float)]); g = np.concatenate([[1.0], np.asarray(g, float)])
    below = np.nonzero(g < level)[0]
    if len(below) == 0:
        return float("nan")
    i = below[0]
    x = lags[i - 1] + (g[i - 1] - level) / (g[i - 1] - g[i]) * (lags[i] - lags[i - 1])
    return 2.0 * x


# ---------------------------------------------------------------- a synthetic place
def psf_filter(field: np.ndarray, w0_px: float, fwhm_amp_bins: float = SPEC_FWHM_AMP, centre: float = SPEC_CENTRE) -> np.ndarray:
    """Band-limit a white complex field (..., NX, NZ) as the instrument does: along depth the Gaussian spectrum
    of amplitude FWHM `fwhm_amp_bins` (FFT bins), across a Gaussian amplitude response exp(-2 x^2 / w0^2) (field
    correlation exp(-d^2 / w0^2)). The mean power is kept."""
    nz, nx = field.shape[-1], field.shape[-2]
    q = np.fft.fftfreq(nz) * nz
    wz = np.exp(-0.5 * ((q - centre) / (fwhm_amp_bins / 2.3548)) ** 2)
    wz /= np.sqrt((wz ** 2).mean())
    out = np.fft.ifft(np.fft.fft(field, axis=-1) * wz, axis=-1)
    if w0_px > 0:
        fx = np.fft.fftfreq(nx)
        sig = w0_px / 2.0
        wx = np.exp(-2.0 * (np.pi * sig * fx) ** 2)
        wx /= np.sqrt((wx ** 2).mean())
        out = np.fft.ifft(np.fft.fft(out, axis=-2) * wx[:, None], axis=-2)
    return out


def white(rng, shape) -> np.ndarray:
    return (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2.0)


def synth_place(rng, static_power: np.ndarray, moving_power: np.ndarray, noise_power: float = 1.0,
                w0_px: float = 1.3, nrep: int = NREP, shifts=None, phases=None, static_field=None, static_rho: float = 1.0) -> np.ndarray:
    """One place, one channel: (nrep, NX, NZ). Scatterers of power `static_power` (NX, NZ) that stay and of
    power `moving_power` that are new in every repeat, seen through the instrument's response, plus white
    noise (band-limited along depth as the signal). shifts: per repeat (dz, dx) of the tissue (the registration should return them); phases: per repeat
    (offset[NX], slope[NX]). static_field: a white field to reuse (correlated places). static_rho: field
    correlation of the static scatterers between neighbouring repeats (1: they do not change)."""
    nx, nz = static_power.shape
    s = white(rng, (nx, nz)) if static_field is None else static_field
    out = np.empty((nrep, nx, nz), np.complex64)
    z = np.arange(nz)
    for r in range(nrep):
        if r > 0 and static_rho < 1.0:
            # the static scatterers as the beam sees them change a little from repeat to repeat (the beam or the eye
            # has moved): field correlation static_rho between neighbouring repeats
            s = static_rho * s + np.sqrt(1.0 - static_rho ** 2) * white(rng, (nx, nz))
        scat = np.sqrt(static_power) * s + np.sqrt(moving_power) * white(rng, (nx, nz))
        f = psf_filter(scat, w0_px)
        if shifts is not None:
            dz, dx = shifts[r]
            f = shift_apply(f, -dz, -int(dx))          # the tissue moved by (dz, dx): f'(x, z) = f(x - dx, z - dz)
        if phases is not None:
            off, slope = phases[r]
            f = f * np.exp(1j * (off[:, None] + slope[:, None] * z[None, :]))
        # the noise of the real tomogram has the spectrum of the signal along depth (it passes the same window:
        # q0_stage1_stats) and is independent from A-line to A-line
        out[r] = f + np.sqrt(noise_power) * psf_filter(white(rng, (nx, nz)), 0.0)
    return out
