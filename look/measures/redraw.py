"""Is it the course of the fine threads or their brightness? Of each picture: its own second order numbers; those of its threads drawn again
with one brightness (course alone); and of its threads' brightness put on the threads of another picture's course is not asked.
python redraw.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.morphology import skeletonize
from uneven import at_the_tissue, grey, reference
from tell import features
Z = 3


def lines(p, low):
    q = nd.zoom(p, Z, order=3)
    e = hessian_matrix_eigvals(hessian_matrix(q, sigma=1.0 * Z, order="rc", use_gaussian_derivatives=False))[1]
    r = np.maximum(-e, 0)
    line = skeletonize(r > low * np.percentile(r, 95))
    return q, line


def drawn(q, line, keep):
    """The threads again: every one with the brightness that it has (evened over 10 um), or all with one."""
    s = nd.gaussian_filter(q, 0.7 * Z)
    v = np.where(line, s if keep else 1.0, 0.0)
    a = nd.gaussian_filter(v, 0.95 * Z)
    return nd.zoom(a, 1 / Z, order=1) * 1.0


rows = {}
for g in sys.argv[1:]:
    n, path = g.split("=", 1)
    p = at_the_tissue(grey(path), reference).astype(float) / 255.0
    q, line = lines(p, 0.10)
    f0, names = features(p, 96)
    f1, _ = features(drawn(q, line, False), 96)
    f2, _ = features(drawn(q, line, True), 96)
    rows[n] = [f.mean(axis=0) for f in (f0, f1, f2)]
show = [k for k, n in enumerate(names) if n.startswith(("3.0 by", "4.2 by", "6.0 by")) and n.endswith((" 45", " 67", " 90"))] + [10, 11, 12, 13]
real = [n for n in rows if not n.startswith("e")]; sim = [n for n in rows if n.startswith("e")]
print(f"{'':26s} the picture: real  sim  gap/sd | course alone: real sim gap/sd | with brightness: real sim gap/sd")
for k in show:
    t = f"{names[k]:26s}"
    for w in range(3):
        a, b = np.array([rows[n][w][k] for n in real]), np.array([rows[n][w][k] for n in sim])
        t += f" {a.mean():8.3f} {b.mean():8.3f} {(b.mean() - a.mean()) / np.sqrt(0.5 * (a.var(ddof=1) + b.var(ddof=1))):6.1f} |"
    print(t)
