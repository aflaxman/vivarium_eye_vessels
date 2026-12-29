"""squares.py NAME=PATTERN[:KEYS] ... : how unlike the parts of one picture are. Squares of 0.3 and 0.6 mm outside 0.75 mm from the centre; in each the mean grey, the 95th hundredth, the share of black, the strength of the fine grain (spread of the
picture less its mean over 1.2 pixels) over the mean, and how directed it is (coherence of the structure tensor); read are the spread between the squares over their mean, and that of neighbours alike."""
import glob, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
yy, xx = np.mgrid[:300, :300]; R = np.hypot(yy - 149.5, xx - 149.5)


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); r = {}; fine = a - nd.gaussian_filter(a, 1.2); mid = nd.gaussian_filter(a, 1.2) - nd.gaussian_filter(a, 4); gx, gy = nd.sobel(nd.gaussian_filter(a, 1), 1), nd.sobel(nd.gaussian_filter(a, 1), 0)
    for w in (30, 60):
        v = []
        for i in range(0, 300, w):
            for j in range(0, 300, w):
                c = (slice(i, i + w), slice(j, j + w))
                if (R[c] > 75).mean() < 0.95: continue
                b = a[c]; m = b.mean(); jx, jy, jxy = (gx[c] ** 2).mean(), (gy[c] ** 2).mean(), (gx[c] * gy[c]).mean(); v.append([m, np.percentile(b, 95), (b <= 2).mean(), fine[c].std() / m, mid[c].std() / m, np.hypot(jx - jy, 2 * jxy) / (jx + jy)])
        v = np.array(v); s = v.std(0); u = v.mean(0)
        for k, n in enumerate(("mean", "95th", "black", "fine over mean", "net over mean")): r[f"{w * 10} {n}: spread"] = s[k] / (u[k] if n != "black" else 1)
        r[f"{w * 10} directed"] = u[5]
        if w == 30: r["fine over mean"], r["net over mean"] = u[3], u[4]; r["300 fine with mean"] = np.corrcoef(v[:, 0], v[:, 3])[0, 1]
    return r


if __name__ == "__main__":
    K = {}
    for arg in sys.argv[1:]:
        n, p = arg.split("=", 1); p, _, keys = p.partition(":"); K[n] = [one(f) for f in ([p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p)))]
    first = list(K)[0]; print(f"{'':28s}{first:>8s}{'sd':>8s}" + "".join(f"{n:>16s}" for n in list(K)[1:]))
    for key in K[first][0]:
        x = np.array([q[key] for q in K[first]]); m = np.median(x); s = max((np.percentile(x, 75) - np.percentile(x, 25)) / 1.349, 1e-9); print(f"{key:28s}{m:8.3f}{s:8.3f}" + "".join(f"{np.median([q[key] for q in K[n]]):9.3f}{(np.median([q[key] for q in K[n]]) - m) / s:+6.1f} " for n in list(K)[1:]))
