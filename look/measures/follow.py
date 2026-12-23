"""How far a fine thread can be followed about straight on: of the ridges of a picture at an equal length of line, the length of
the longest path through every ridge pixel within one of eight cones (path openings, a gap of one pixel allowed).
python follow.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.morphology import skeletonize
from by_rim import centre
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Z = 2  # pixels of 5 um
Q = (0.25, 0.5, 0.75, 0.9, 0.97)


def onward(line, gap):
    """Longest path downwards (row to row, one column aside at the most) that begins at every pixel, in rows; ``gap``: rows
    without a line that may be crossed one at a time."""
    h, w = line.shape
    far = np.zeros((h + 2, w + 2))
    miss = np.zeros((h + 2, w + 2))  # length onward from a pixel that is no line, one gap allowed
    for i in range(h - 1, -1, -1):
        down = np.maximum(np.maximum(far[i + 1, :-2], far[i + 1, 1:-1]), far[i + 1, 2:])
        over = np.maximum(np.maximum(miss[i + 1, :-2], miss[i + 1, 1:-1]), miss[i + 1, 2:]) if gap else 0.0
        far[i, 1:-1] = np.where(line[i], 1 + np.maximum(down, over), 0)
        miss[i, 1:-1] = np.where(~line[i], np.where(down > 0, 1 + down, 0), 0)
    return far[:h, 1:-1]


def paths(line, gap=True):
    best = np.zeros(line.shape)
    for turn in (0, 1):
        m = np.rot90(line, turn)
        for skew in (False, True):
            if skew:  # the diagonal ways: shear a copy
                h, w = m.shape
                s = np.zeros((h, w + h), bool)
                for i in range(h):
                    s[i, i : i + w] = m[i]
                a = onward(s, gap) + onward(s[::-1], gap)[::-1] - 1
                v = np.zeros((h, w))
                for i in range(h):
                    v[i] = a[i, i : i + w]
                v = v * 1.2
                s = np.zeros((h, w + h), bool)
                for i in range(h):
                    s[i, h - i : h - i + w] = m[i]
                a = onward(s, gap) + onward(s[::-1], gap)[::-1] - 1
                for i in range(h):
                    v[i] = np.maximum(v[i], 1.2 * a[i, h - i : h - i + w])
            else:
                v = (onward(m, gap) + onward(m[::-1], gap)[::-1] - 1) * 1.08
            best = np.maximum(best, np.rot90(np.where(m, v, 0), -turn))
    return best


def follow(path, long=20.0):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.zoom(nd.binary_dilation(centre(p), iterations=3).astype(float), Z, order=0) > 0.5
    q = nd.zoom(p, Z, order=3)
    out = out[: q.shape[0], : q.shape[1]]
    wide = nd.binary_dilation(nd.binary_opening(nd.gaussian_filter(q, 0.8 * Z) > 180, iterations=Z), iterations=int(1.5 * Z))
    e = hessian_matrix_eigvals(hessian_matrix(q, sigma=1.0 * Z, order="rc", use_gaussian_derivatives=False))[1]
    ridge = np.maximum(-e, 0) * (~wide & ~out)
    area = (~wide & ~out).sum() * (0.01 / Z) ** 2
    lo, hi = 0.0, np.percentile(ridge, 99)
    for _ in range(14):
        cut = 0.5 * (lo + hi)
        n = skeletonize(ridge > cut).sum() * 0.01 / Z * 1.12 / area
        lo, hi = (cut, hi) if n > long else (lo, cut)
    line = skeletonize(ridge > cut)
    v = paths(line)[line] * 10 / Z
    return np.quantile(v, Q), (v > 150).mean(), (v > 250).mean()


if __name__ == "__main__":
    print(f"{'':10s} straight-on length in um: " + " ".join(f"p{int(100 * q):02d}  " for q in Q) + "  share over 150, 250 um")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        r = [follow(path, l) for l in (15.0, 21.0)]
        print(f"{n:10s} " + "   ||   ".join(" ".join(f"{v:5.0f}" for v in x[0]) + f"  {x[1]:.3f} {x[2]:.3f}" for x in r))
