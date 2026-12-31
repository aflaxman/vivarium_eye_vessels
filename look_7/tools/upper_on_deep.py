"""upper_on_deep.py NAME=PATTERN_OF_DEEP ... : what the superficial picture does to the deep picture of the same scan (outside 0.95 mm from the middle, without border).
Rows: correlation of the two pictures at no shift and at the ring of 6 to 8 px, by band (differences of Gaussians, sigma in px); then the mean deep grey and the deep fine contrast (sd of the band 0.7 to 2 px) where the superficial grey is in its lowest
quarter, middle half, highest quarter, highest twentieth, each over the mean of the picture. PATTERN_OF_DEEP ends in _deep.png; the superficial one is found beside it."""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

def pair(d):
    for u in (d.replace("_deep.png", ".png"), d.replace("_deep.png", "_superficial.png")):
        if os.path.exists(u): return u
def load(p):
    a = np.asarray(Image.open(p).convert("L"), float)
    if a.shape[0] != 300: a = np.asarray(Image.fromarray(a.astype("uint8")).resize((300, 300), Image.LANCZOS), float)
    return a
y, x = np.mgrid[:300, :300]; R = np.hypot(x - 149.5, y - 149.5) * .01; W = (R > .95) & (x > 4) & (x < 295) & (y > 4) & (y < 295)
BANDS = [(.7, 1.4), (1.4, 2.8), (2.8, 5.6), (5.6, 11.2), (11.2, 22.4)]
def g(a, s): return nd.gaussian_filter(a, s, mode="nearest")
def one(d):
    D, U = load(d), load(pair(d)); out = []
    for a, b in BANDS:
        p, q = g(U, a) - g(U, b), g(D, a) - g(D, b); p = (p - p[W].mean()) / p[W].std(); q = (q - q[W].mean()) / q[W].std(); c = [(p * np.roll(q, (i, j), (0, 1)))[W].mean() for i in range(-8, 9) for j in range(-8, 9) if 36 <= i * i + j * j <= 64]
        out += [(p * q)[W].mean(), np.mean(c)]
    u = g(U, 1.0); qs = np.quantile(u[W], [.25, .75, .95]); f = (g(D, .7) - g(D, 2.0)) ** 2; m = D[W].mean(); mf = f[W].mean()
    for z in (u < qs[0], (u >= qs[0]) & (u < qs[1]), u >= qs[1], u >= qs[2]): z = z & W; out += [D[z].mean() / m, np.sqrt(f[z].mean() / mf)]
    return out
names = [f"corr {a}-{b} px, {w}" for a, b in BANDS for w in ("no shift", "ring")] + [f"{w} where upper {z}" for z in ("lowest 25 %", "middle 50 %", "highest 25 %", "highest 5 %") for w in ("deep grey", "deep contrast")]


if __name__ == "__main__":
    fam = {}
    for a in sys.argv[1:]:
        n, _, p = a.partition("="); fs = [f for f in sorted(glob.glob(p)) if pair(f)]; fam[n] = np.array([one(f) for f in fs]); print(n, len(fs))
    first = next(iter(fam)); sd = fam[first].std(0, ddof=1)
    print(f"{'':44s}" + "".join(f"{n:>10s}" for n in fam) + "   (sd of the first)")
    for k, n in enumerate(names): print(f"{n:44s}" + "".join(f"{v[:, k].mean():10.3f}" for v in fam.values()) + f"{sd[k]:10.3f}")
