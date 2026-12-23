"""How bright the fine strands of a picture are, strand by strand: quartiles of their means, the spread between strands,
the spread along them, how long they are and how many junctions there are. python strand_spread.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.morphology import skeletonize
from by_rim import centre
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Z = 3  # pixels of 3.3 um


def strands(path, low=0.10):
    p = at_the_tissue(grey(path), reference).astype(float)
    m = nd.binary_dilation(centre(p), iterations=2)
    q = nd.zoom(p, Z, order=3)
    s = nd.gaussian_filter(q, 0.7 * Z)
    e = hessian_matrix_eigvals(hessian_matrix(q, sigma=1.0 * Z, order="rc", use_gaussian_derivatives=False))[1]
    ridge = np.maximum(-e, 0) * (1.0 * Z) ** 2
    line = skeletonize(ridge > low * np.percentile(ridge, 95))
    wide = nd.binary_dilation(nd.binary_opening(s > 175, iterations=int(1.15 * Z)), iterations=int(1.2 * Z))
    out = nd.zoom(m.astype(float), Z, order=0) > 0.5
    line &= ~wide & ~out[: line.shape[0], : line.shape[1]]
    n = nd.convolve(line.astype(int), np.ones((3, 3), int), mode="constant") - 1
    joint = line & (n >= 3)
    lab, k = nd.label(line & ~nd.binary_dilation(joint, iterations=1), np.ones((3, 3)))
    ids = np.arange(1, k + 1)
    size = nd.sum(np.ones_like(lab), lab, ids) * 10 / Z * 1.12  # um
    mean, sd = nd.mean(s, lab, ids), nd.standard_deviation(s, lab, ids)
    junctions = nd.label(nd.binary_dilation(joint, iterations=2))[1]
    area = (~wide & ~out).sum() * (0.01 / Z) ** 2
    return size, mean, sd, junctions / area, size.sum() / 1000 / area


if __name__ == "__main__":
    print(f"{'':12s} {'mm/mm2':>7s} {'joints':>7s} {'long':>6s} | " + " ".join(f"{v:>5s}" for v in ("p10", "p25", "p50", "p75", "p90")) + " | between along  rel.b rel.a")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        size, mean, sd, joints, long = strands(path)
        ok = size >= 35
        w = size[ok]; o = np.argsort(mean[ok]); c = np.cumsum(w[o]) / w.sum(); q = [mean[ok][o][np.searchsorted(c, v)] for v in (0.1, 0.25, 0.5, 0.75, 0.9)]
        mu = np.average(mean[ok], weights=w); b = np.sqrt(np.average((mean[ok] - mu) ** 2, weights=w)); a = np.sqrt(np.average(sd[ok] ** 2, weights=w))
        print(f"{n:12s} {long:7.1f} {joints:7.0f} {np.average(size, weights=size):6.0f} | " + " ".join(f"{v:5.0f}" for v in q) + f" | {b:7.1f} {a:5.1f}  {b / mu:5.3f} {a / mu:5.3f}")
