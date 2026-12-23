"""How much line there is of every width and brightness: at every place of a centre line the width at half height across it and the
grey of the crest; mm per mm2 by classes of width, and what share of each width class has another at its two ends.
python widths.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.morphology import skeletonize
from by_rim import centre
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Z = 3
W = [0, 19, 23, 27, 32, 38, 46, 200]


def widths(path):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.zoom(nd.binary_dilation(centre(p), iterations=2).astype(float), Z, order=0) > 0.5
    q = nd.zoom(p, Z, order=3); out = out[: q.shape[0], : q.shape[1]]
    # smooth along the thread so that a gap does not count: mean over five places along the direction
    s = nd.gaussian_filter(q, 0.6 * Z)
    gy, gx = np.gradient(nd.gaussian_filter(q, 1.0 * Z))
    a, b, c = (nd.gaussian_filter(v, 1.6 * Z) for v in (gx * gx, gy * gy, gx * gy))
    th = 0.5 * np.arctan2(2 * c, a - b)  # across
    best = np.zeros(q.shape)
    for k in (1.0, 1.6, 2.4, 3.4):
        e = hessian_matrix_eigvals(hessian_matrix(q, sigma=k * Z, order="rc", use_gaussian_derivatives=False))[1]
        best = np.maximum(best, np.maximum(-e, 0) * (k * Z) ** 1.5)
    line = skeletonize(best > 0.16 * np.percentile(best, 97)) & ~out
    y, x = np.nonzero(line)
    t = th[y, x]; ux, uy = np.cos(t), np.sin(t)
    off = np.arange(-9 * Z, 9 * Z + 1)
    prof = np.zeros((len(y), len(off)))
    for along in (-1.6, -0.8, 0, 0.8, 1.6):
        cy = y[:, None] + off[None] * uy[:, None] + along * Z * ux[:, None]
        cx = x[:, None] + off[None] * ux[:, None] - along * Z * uy[:, None]
        prof += nd.map_coordinates(s, [cy, cx], order=1, mode="nearest") / 5
    mid = len(off) // 2
    near = prof[:, mid - Z : mid + Z + 1]; top = near.max(axis=1); at = near.argmax(axis=1) + mid - Z
    half = 0.5 * top
    w = np.zeros(len(y))
    for i in range(len(y)):
        r = at[i]
        while r < len(off) - 1 and prof[i, r] > half[i]: r += 1
        l = at[i]
        while l > 0 and prof[i, l] > half[i]: l -= 1
        w[i] = r - l - 1 + 0.5
    w = w * 10 / Z
    area = (~out).sum() * (0.01 / Z) ** 2
    mm = 0.01 / Z * 1.12
    return w, top, mm / area, (y, x)


if __name__ == "__main__":
    print(f"{'':10s} mm per mm2 by width in um: " + " ".join(f"{a:3d}-{b:3d}" for a, b in zip(W[:-1], W[1:])) + "   | of those over 215 grey")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        w, top, each, _ = widths(path)
        h = [((w >= a) & (w < b)).sum() * each for a, b in zip(W[:-1], W[1:])]
        k = [((w >= a) & (w < b) & (top > 215)).sum() * each for a, b in zip(W[:-1], W[1:])]
        print(f"{n:10s} {'':27s}" + " ".join(f"{v:7.2f}" for v in h) + "   | " + " ".join(f"{v:5.2f}" for v in k))
