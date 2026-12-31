"""acf2d.py SAVED=PATTERN NAME=PATTERN ... : the likeness of the outer field with itself at small steps: rows dy = 0..4 (slow axis), columns dx = 0..5 (fast axis), mean over the pictures after a high pass (the bell of 60 um taken off); and the same along the other axis, to tell jitter between rows (the likeness of neighbouring rows is broad in dx) from blur along a row."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
AGAIN = ("good062", "good074", "good077", "good053", "good068")


def read(f):
    a = np.asarray(Image.open(f).convert("L"), float); a = a - nd.gaussian_filter(a, 6.0); y, x = np.mgrid[:300, :300] / 100 - 1.495; k = (np.hypot(x, y) > 0.75) & (np.maximum(abs(x), abs(y)) < 1.4); a = np.where(k, a - a[k].mean(), 0); out = np.zeros((6, 6)); v0 = (a[k] ** 2).mean()
    for dy in range(6):
        for dx in range(6):
            t = []
            for s in ((1, -1) if dx and dy else (1,)):
                p, q = a[: 300 - dy or None], a[dy:]
                if s * dx > 0: p, q = p[:, : 300 - dx], q[:, dx:]
                elif s * dx < 0: p, q = p[:, dx:], q[:, : 300 - dx]
                w = (p != 0) & (q != 0); t.append((p * q)[w].mean())
            out[dy, dx] = np.mean(t) / v0
    return out


if __name__ == "__main__":
    sets = {a.split("=")[0]: [f for f in sorted(glob.glob(a.split("=")[1])) if not any(k in f for k in AGAIN)] for a in sys.argv[1:]}
    with Pool(4, initializer=os.setsid) as pool: got = {n: np.array(pool.map(read, f, chunksize=2)) for n, f in sets.items()}
    np.set_printoptions(linewidth=150, precision=3, suppress=True); first = next(iter(got)); m, s = got[first].mean(0), got[first].std(0, ddof=1)
    for n, v in got.items():
        print(f"\n{n}: rows apart (down) dy = 0..5, columns apart dx = 0..5"); print(v.mean(0))
        if n != first: print("in spreads"); print(np.round((v.mean(0) - m) / np.where(s > 0, s, 1), 1))
        # the width in dx of the likeness at dy, and in dy at dx: by the ratio of the first two entries
        r = v / v[:, :, :1]; c = v / v[:, :1, :]; print("likeness at dx = 1, 2 over that at 0, by dy:", np.round(r.mean(0)[:4, 1:3], 3).tolist(), " | at dy = 1, 2 over that at 0, by dx:", np.round(c.mean(0)[1:3, :4].T, 3).tolist())
