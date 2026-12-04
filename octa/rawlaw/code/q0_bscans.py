"""Q0, pictures of single places: structure (log intensity, mean of the 4 repeats and both channels) and a plain
amplitude decorrelation (full spectrum, mean of the 3 neighbouring pairs, 3 x 3 box), no registration.
Also: complex correlation of neighbouring A-lines and neighbouring depth samples, to compare the pitches.
    python -I q0_bscans.py TOMRAW OUT.png
"""
import sys
import h5py
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import uniform_filter

raw, out = sys.argv[1:3]
places = [20, 70, 120, 170, 220]
fig, ax = plt.subplots(len(places), 2, figsize=(16, 3.2 * len(places)))
with h5py.File(raw, "r") as f:
    ds = f["tomRaw"]
    for i, y in enumerate(places):
        t = ds[:, 4 * y:4 * y + 4]
        t = (t["real"] + 1j * t["imag"]).astype(np.complex64)    # (2, 4, 448, 300)
        inten = (np.abs(t) ** 2)
        noise = inten[..., :25].mean(axis=(1, 2, 3))
        s = inten.mean(axis=(0, 1))
        a = np.abs(t)
        num = (a[:, :-1] * a[:, 1:])
        den = 0.5 * (a[:, :-1] ** 2 + a[:, 1:] ** 2)
        d = 1 - uniform_filter(num.mean(axis=(0, 1)), 3) / uniform_filter(den.mean(axis=(0, 1)), 3)
        ax[i, 0].imshow(10 * np.log10(s.T), cmap="gray", aspect="auto", vmin=74, vmax=105)
        ax[i, 0].set_title(f"place {y}: log intensity (dB), depth sample down, A-line across")
        snr = s / noise.mean()
        ax[i, 1].imshow(np.where(snr.T > 2, d.T, 0), cmap="gray", aspect="auto", vmin=0, vmax=0.35)
        ax[i, 1].set_title(f"place {y}: amplitude decorrelation, full spectrum, 3 pairs, 3x3 box, where SNR > 2")
        # complex correlation of neighbours in bright tissue, channel 1, repeat 0
        c = t[1, 0]
        w = (np.abs(c) ** 2 > 20 * noise[1])
        def g(a, b, m):
            return abs((a * np.conj(b))[m].sum()) / np.sqrt((np.abs(a) ** 2)[m].sum() * (np.abs(b) ** 2)[m].sum())
        gx = [g(c[:-k], c[k:], w[:-k] & w[k:]) for k in (1, 2, 3)]
        gz = [g(c[:, :-k], c[:, k:], w[:, :-k] & w[:, k:]) for k in (1, 2, 3, 4, 5, 6)]
        print(f"place {y}: noise {10*np.log10(noise)} dB; |g| along x lags 1-3 {np.round(gx,3)}; along z lags 1-6 {np.round(gz,3)}")
plt.tight_layout()
plt.savefig(out, dpi=70)
