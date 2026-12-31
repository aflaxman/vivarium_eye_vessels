"""sharp_long.py NAME=PATTERN ... : as sharp_black.py for the long part of the changes from place to place: tiles of 375 um (8 x 8) outside .75 mm of the middle; in each the energies of four bands (4-8, 9-18, 20-40 um and the pixel noise under 4 um),
the mean, the share of black pixels, the mean of what is above black, the mean grey of the brightest tenth. Pooled over pictures after the mean of the picture is taken off: spreads, the correlation matrix, and the regression of sharpness on the others. env JOBS."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
NAMES = ["pixel/fine", "fine/middle", "middle/coarse", "contrast", "mean", "black", "above", "top tenth"]


def read(f):
    a = np.asarray(Image.open(f).convert("L"), float); u = 3000.0 / a.shape[0]; g = lambda s: nd.gaussian_filter(a, s / u, mode="reflect")
    b = [a - g(4), g(4) - g(8), g(9) - g(18), g(20) - g(40)]; k = 8; n = a.shape[0] // k; rows = []
    y, x = (np.mgrid[:k, :k] + .5) * 3 / k - 1.5; keep = np.hypot(x, y) > .75
    for i in range(k):
        for j in range(k):
            if not keep[i, j]: continue
            s = (slice(i * n, (i + 1) * n), slice(j * n, (j + 1) * n)); e = [np.log((v[s] ** 2).mean() + 1e-3) for v in b]; t = a[s]; top = np.sort(t.ravel())[-t.size // 10:].mean()
            rows.append([e[0] - e[1], e[1] - e[2], e[2] - e[3], e[2], t.mean(), (t < 3).mean(), t[t >= 3].mean(), top])
    r = np.array(rows); return r - r.mean(0)


if __name__ == "__main__":
    sets = {a.split("=")[0]: sorted(glob.glob(a.split("=")[1])) for a in sys.argv[1:]}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: got = {n: np.vstack(pool.map(read, f)) for n, f in sets.items()}
    print("spread between tiles"); [print(f"{k:16s}" + "".join(f"{v[:, i].std():9.3f}" for v in got.values())) for i, k in enumerate(NAMES)]
    print("correlation with fine/middle"); [print(f"{k:16s}" + "".join(f"{np.corrcoef(v[:, 1], v[:, i])[0, 1]:9.3f}" for v in got.values())) for i, k in enumerate(NAMES)]
    print("correlation with middle/coarse"); [print(f"{k:16s}" + "".join(f"{np.corrcoef(v[:, 2], v[:, i])[0, 1]:9.3f}" for v in got.values())) for i, k in enumerate(NAMES)]
    print("correlation with contrast"); [print(f"{k:16s}" + "".join(f"{np.corrcoef(v[:, 3], v[:, i])[0, 1]:9.3f}" for v in got.values())) for i, k in enumerate(NAMES)]
    print("fine/middle after contrast and mean are taken off: spread, and its correlation with the others")
    rest = {}
    for n, v in got.items(): M = v[:, [3, 4]]; rest[n] = v[:, 1] - M @ np.linalg.lstsq(M, v[:, 1], rcond=None)[0]
    print(f"{'spread':16s}" + "".join(f"{r.std():9.3f}" for r in rest.values())); [print(f"{k:16s}" + "".join(f"{np.corrcoef(rest[n], v[:, i])[0, 1]:9.3f}" for n, v in got.items())) for i, k in enumerate(NAMES)]
