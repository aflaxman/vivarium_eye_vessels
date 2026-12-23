"""Do whole lines of a picture lie displaced against their neighbours? For every row the displacement (px) along x and along y that best
explains its difference from the mean of the two rows beside it, by quarters of its length (four estimates from separate tissue); if a
line moved as a whole the four agree. Given: the mean correlation between the estimates of different quarters, and the common part
(px rms) that this makes; for rows and, as a check, for columns.   python jitter.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from uneven import at_the_tissue, grey, reference


def lines(p, parts=4):
    n = p.shape[0]
    mean = 0.5 * (p[:-2] + p[2:]); r = p[1:-1] - mean
    gx = np.gradient(mean, axis=1); gy = 0.5 * (p[2:] - p[:-2])
    w = n // parts; out = []
    for k in range(parts):
        s = slice(k * w + 2, (k + 1) * w - 2)
        a, b, c = (gx[:, s] ** 2).sum(1), (gy[:, s] ** 2).sum(1), (gx[:, s] * gy[:, s]).sum(1)
        u, v = (r[:, s] * gx[:, s]).sum(1), (r[:, s] * gy[:, s]).sum(1)
        det = a * b - c * c + 1e-6
        out.append(np.stack([-(b * u - c * v) / det, -(a * v - c * u) / det]))
    return np.array(out)  # parts, 2, rows


def common(p):
    e = lines(p); res = []
    for d in (0, 1):
        z = e[:, d]; z = z - z.mean(1, keepdims=True)
        lim = 3 * np.median(np.abs(z)) * 1.48; z = np.clip(z, -lim, lim)
        c = np.cov(z); off = c[~np.eye(len(c), dtype=bool)].mean(); var = np.trace(c) / len(c)
        res += [off / var, np.sign(off) * np.sqrt(abs(off))]
    return res


if __name__ == "__main__":
    print(f"{'':12s} rows: along x corr  px | along y corr  px || columns: along them corr px | across corr px     (error of a correlation about 0.03)")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); p = at_the_tissue(grey(path), reference).astype(float)
        a, b = common(p), common(p.T)
        print(f"{n:12s} {a[0]:12.3f} {a[1]:6.3f} | {a[2]:8.3f} {a[3]:6.3f} || {b[0]:18.3f} {b[1]:6.3f} | {b[2]:8.3f} {b[3]:6.3f}")
