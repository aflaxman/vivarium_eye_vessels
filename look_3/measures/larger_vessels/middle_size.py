"""Area (mm2) and evenness of the dark middle of pictures: python middle_size.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from larger import *


def middle(raw):
    m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); px = 3.0 / m.shape[0]; a = m.sum() * px**2; ys, xs = np.nonzero(m); c = np.cov(xs, ys); w = np.sqrt(np.linalg.eigvalsh(c)); return a, 2 * np.sqrt(a / np.pi), w[1] / w[0]


if __name__ == "__main__":
    for g in sys.argv[1:]:
        n, p = g.split("=", 1); a, d, r = middle(G(p)); print(f"{n:14s} area {a:.3f} mm2, as wide as a disc of {1000 * d:.0f} um, long over short {r:.2f}")
