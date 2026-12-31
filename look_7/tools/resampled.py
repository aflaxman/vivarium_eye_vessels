"""resampled.py NAME=PATTERN ... : traces of what was done to the files: by column and by row (mean over all pictures) the size of the second difference over that of the local contrast; its spectrum over position tells a block grid (period 8) or a resampling (any fixed period). And the comb of the greys."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
for a in sys.argv[1:]:
    n, p = a.split("=", 1); X = np.stack([np.asarray(Image.open(f).convert("L"), float) for f in sorted(glob.glob(p))]); print(n, X.shape, "infos", {str(sorted(Image.open(f).info.items()))[:80] for f in sorted(glob.glob(p))[:3]})
    for axis, name in ((2, "columns"), (1, "rows")):
        d2 = np.abs(np.diff(X, 2, axis=axis)); d1 = np.abs(np.diff(X, 1, axis=axis)); other = 1 if axis == 2 else 2; e = X.std(axis=other).mean(0)
        for lab, d in (("second", d2), ("first", d1)):
            v = d.mean(axis=(0, other)); m = e[: len(v)]; r = v / nd.uniform_filter1d(v, 31, mode="nearest"); r = r - r.mean(); F = np.abs(np.fft.rfft(r * np.hanning(len(r)))) ** 2; f = np.fft.rfftfreq(len(r)); floor = np.median(F[8:]); k = np.argsort(-F[8:])[:5] + 8; print(f"  {name:8s} {lab:6s} sd of the ripple {r.std():.4f}; strongest periods " + ", ".join(f"{1 / f[i]:.2f} px ({F[i] / floor:.0f})" for i in k), " at period 8:", round(float(F[np.argmin(abs(f - 1 / 8))] / floor), 1), " 4:", round(float(F[np.argmin(abs(f - 1 / 4))] / floor), 1), " 2.67:", round(float(F[np.argmin(abs(f - 3 / 8))] / floor), 1), " 2:", round(float(F[-1] / floor), 1))
    h = np.bincount(X.astype(int).ravel(), minlength=256) / X.size * 1000; print("  per mille at greys 0 to 24", np.round(h[:25], 1).tolist()); s = nd.median_filter(h, 7); print("  odd greys (over their neighbours)", [(i, round(h[i] / s[i], 2)) for i in range(2, 200) if s[i] > .05 and abs(np.log(h[i] / s[i])) > .25][:20])
