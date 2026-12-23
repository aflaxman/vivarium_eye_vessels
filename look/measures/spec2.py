"""The power of the net away from wide vessels and the dark centre, by frequency (cycles a pixel of 10 um)
and by direction: rows (varying along x), columns, diagonals; over the total of the picture's net.
    python spec2.py NAME=PICTURE ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES
EDGES = (0.03, 0.08, 0.13, 0.18, 0.23, 0.28, 0.33, 0.38, 0.43, 0.5, 0.6)


def spec(raw, barred=None, side=40, step=10):
    p = np.minimum(at_the_tissue(raw, reference).astype(float) / 255.0, 0.8)
    d = ndimage.distance_transform_edt(~belt.zone_of(raw))
    wide = ndimage.binary_opening(ndimage.gaussian_filter(at_the_tissue(raw, reference) / 255.0, 2.0) > 0.52, iterations=1)
    bad = (d < 12) | ndimage.binary_dilation(wide, iterations=3)
    if barred is not None:
        x0, y0, x1, y1 = barred; bad[y0:y1, x0:x1] = True
    ok = ~bad
    mean = ndimage.gaussian_filter(np.where(ok, p, 0.0), 6.0) / np.maximum(ndimage.gaussian_filter(ok.astype(float), 6.0), 1e-3)
    q = np.where(ok, p - mean, 0.0)
    h = np.hanning(side + 2)[1:-1]; w = h[:, None] * h[None]
    n = 80
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing="ij")
    f = np.hypot(fx, fy); a = np.degrees(np.arctan2(fy, fx)) % 180
    total = 0.0; c = 0
    for i in range(0, raw.shape[0] - side, step):
        for j in range(0, raw.shape[1] - side, step):
            m = ok[i : i + side, j : j + side]
            if (m * w).sum() < 0.75 * w.sum():
                continue
            total = total + np.abs(np.fft.fft2(q[i : i + side, j : j + side] * w, (n, n))) ** 2; c += 1
    total = total / c
    allp = total[f > 0.03].sum()
    ring = [100 * total[(f >= lo) & (f < hi)].sum() / allp for lo, hi in zip(EDGES, EDGES[1:])]
    way = []
    for lo, hi in ((0.13, 0.28), (0.28, 0.45)):
        r = (f >= lo) & (f < hi)
        way += [100 * total[r & (np.minimum(np.abs(a - m), 180 - np.abs(a - m)) <= 22.5)].sum() / total[r].sum() for m in (0, 90, 45, 135)]
    return ring, way


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    print(" " * 12 + "".join(f"{lo:6.2f}" for lo in EDGES[:-1]) + " | mid: x    y   d1   d2 | high: x    y   d1   d2")
    for n, p, b in rows:
        ring, way = spec(p, b)
        print(f"{n:12s}" + "".join(f"{v:6.1f}" for v in ring) + " |    " + "".join(f"{v:5.0f}" for v in way[:4]) + " |     " + "".join(f"{v:5.0f}" for v in way[4:]))
