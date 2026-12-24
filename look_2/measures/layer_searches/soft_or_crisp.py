"""Is the net of one kind softer? Greys brought to one distribution. Power by frequency (dB of the whole, windows of 0.6 mm in the net), along rows and along columns apart; the steepest slopes; and how grey the places between lines are.
python soft_or_crisp.py NAME=PICTURE ..."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from net_pieces import *
E = np.array([.02, .05, .08, .11, .15, .20, .26, .33, .40, .48])


def power(p, ok, side=60, step=20):
    w = np.hanning(side + 2)[1:-1]; w = w[:, None] * w[None]; f = np.fft.fftfreq(side); fy, fx = np.meshgrid(f, f, indexing="ij"); r = np.hypot(fx, fy); a = np.abs(np.arctan2(fy, fx)); a = np.minimum(a, np.pi - a); T, c = 0.0, 0
    for i in range(0, 300 - side + 1, step):
        for j in range(0, 300 - side + 1, step):
            if ok[i : i + side, j : j + side].mean() > 0.8:
                q = p[i : i + side, j : j + side].astype(float); q = (q - (q * w).sum() / w.sum()) * w; T = T + np.abs(np.fft.fft2(q)) ** 2; c += 1
    m = T[(r >= .02) & (r < .48)].mean(); ring = lambda k: [10 * np.log10(T[(r >= lo) & (r < hi) & k].mean() / m) for lo, hi in zip(E[:-1], E[1:])]; return ring(a >= 0), ring(a < np.pi / 6), ring(a > np.pi / 3)


def said(raw):
    p = at_the_tissue(raw, REF); ok = where(p); q = p.astype(float); g = np.hypot(q[1:-1, 2:] - q[1:-1, :-2], q[2:, 1:-1] - q[:-2, 1:-1]) / 2; k = ok[1:-1, 1:-1]; s = nd.gaussian_filter(q, 0.7); between = nd.minimum_filter(s, 5) == s; return [*power(p, ok), [np.percentile(g[k], v) for v in (50, 90, 99)], [np.percentile(s[between & ok], v) for v in (10, 50, 90)]]


if __name__ == "__main__":
    np.set_printoptions(linewidth=220, suppress=True, precision=2); kinds = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(said(G(path)))
    for i, t in enumerate(("power, all ways", "along rows", "along columns", "slopes 50, 90, 99 %", "darkest between lines 10, 50, 90 %")):
        print(t)
        for k, v in kinds.items():
            a = np.array([q[i] for q in v]); print(f"   {k:6s}", np.round(a.mean(0), 2), " sd", np.round(a.std(0, ddof=1), 2))
