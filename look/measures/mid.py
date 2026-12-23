"""Vessels of middle size: lines that stand out from the net over a length. The picture smoothed along 12 ways over 120 um by a narrow
strip; where the best way is brighter than the net's own spread by so much, a line. mm per mm2 of such lines in three classes of height,
how far apart their feet lie on wider ones, and how many end in the open. python mid.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from skimage.measure import label
from by_rim import centre
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Z = 2


def strips(p, long=12.0, wide=0.9, ways=24):
    """The mean along a strip of ``long`` px (Gaussian) less that of the ground beside it, the best of the ways."""
    n = p.shape[0]; f = np.fft.fftfreq(n); fy, fx = np.meshgrid(f, f, indexing="ij"); F = np.fft.fft2(p)
    best = np.full(p.shape, -1e9)
    for k in range(ways):
        a = np.pi * k / ways
        u, v = fx * np.cos(a) + fy * np.sin(a), -fx * np.sin(a) + fy * np.cos(a)
        along = np.exp(-2 * np.pi**2 * (long / 2.5) ** 2 * u**2)
        across = np.exp(-2 * np.pi**2 * wide**2 * v**2) - np.exp(-2 * np.pi**2 * (3.2 * wide) ** 2 * v**2)
        best = np.maximum(best, np.fft.ifft2(F * along * across).real)
    return best


def mid(path):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.binary_dilation(centre(p), iterations=4)
    q = nd.zoom(np.minimum(p, 235), Z, order=1); o = nd.zoom(out.astype(float), Z, order=0) > 0.5; o = o[: q.shape[0], : q.shape[1]]
    r = strips(q, 12.0 * Z, 0.9 * Z)
    area = (~o).sum() * (0.01 / Z) ** 2; mm = 0.01 / Z * 1.12
    res = []
    for cut in (45, 60, 75, 90):
        line = skeletonize(r > cut) & ~o
        line = remove_small_objects(line, 12 * Z, connectivity=2)
        ends = (nd.convolve(line.astype(int), np.ones((3, 3), int), mode="constant") == 2) & line
        edge = np.zeros_like(line); edge[4:-4, 4:-4] = True
        joint = (nd.convolve(line.astype(int), np.ones((3, 3), int), mode="constant") >= 4) & line
        res.append((line.sum() * mm / area, (ends & edge).sum() / area, label(joint, connectivity=2).max() / area))
    return res


if __name__ == "__main__":
    print(f"{'':10s} lines over 45, 60, 75, 90: mm/mm2, ends/mm2, joints/mm2")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        print(f"{n:10s} " + " | ".join(f"{a:5.2f} {b:5.1f} {c:5.1f}" for a, b, c in mid(path)))
