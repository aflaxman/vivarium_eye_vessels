"""bands.py NAME=PATTERN[:KEYS] ... : the rows of the dark middle of an upper picture: the mean of a row over at least 40 pixels inside it, less the smooth course over 0.6 mm; the spread of that mean by wavelength (difference of two Gaussians), over what independent pixels would give."""
import glob, os, sys, warnings
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import shape as S
warnings.filterwarnings("ignore")
def one(p):
    a = np.asarray(Image.open(p).convert("L"), float); b = nd.zoom(a, 2, order=3, mode="nearest"); k, _ = S.ridges(nd.gaussian_filter(b, 0.6)); dark = S.middle_of(k)[::2, ::2]; dark = nd.binary_erosion(dark, iterations=5)
    n = dark.sum(1); rows = np.nonzero(n >= 40)[0]
    if len(rows) < 30: return None
    rows = np.arange(rows.min(), rows.max() + 1); m = np.array([a[r][dark[r]].mean() for r in rows]); sd = a[dark].std(); w = n[rows]
    out = [a[dark].mean(), sd]; g = lambda s: nd.gaussian_filter1d(m, s, mode="reflect")
    for lo, hi in ((0, .7), (.7, 1.5), (1.5, 3), (3, 6), (6, 12)): x = (m if lo == 0 else g(lo)) - g(hi); out.append(x.std() / sd * np.sqrt(np.median(w)))
    cols = np.nonzero(dark.sum(0) >= 40)[0]; cols = np.arange(cols.min(), cols.max() + 1); m = np.array([a[:, c][dark[:, c]].mean() for c in cols]); w = dark.sum(0)[cols]
    for lo, hi in ((0, .7), (.7, 1.5), (1.5, 3), (3, 6), (6, 12)): x = (m if lo == 0 else nd.gaussian_filter1d(m, lo, mode="reflect")) - nd.gaussian_filter1d(m, hi, mode="reflect"); out.append(x.std() / sd * np.sqrt(np.median(w)))
    return out
print(f"{'':10s}{'n':>4s}   mean    sd   rows by wavelength: finest, ~10 rows 20-60 um, 60-130, 130-270, 270-540 um | the same for columns")
for a in sys.argv[1:]:
    name, _, rest = a.partition("="); pat, _, keys = rest.partition(":"); pre, _, post = pat.partition("*"); files = [pre + k + post for k in keys.split(",")] if keys else sorted(glob.glob(pat)); v = np.array([x for x in map(one, files) if x])
    for q in (25, 50, 75): print(f"{name if q == 50 else '':10s}{len(v):4d} " + " ".join(f"{x:6.2f}" for x in np.percentile(v, q, axis=0)))
