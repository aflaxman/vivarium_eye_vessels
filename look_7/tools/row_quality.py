"""row_quality.py NAME=FOLDERPATTERN ... : does the quality of a scan change from band to band of its rows (time) ? FOLDERPATTERN holds one * and ends in _deep.png; the upper picture lies beside it (saved: _superficial.png). In every picture the numbers of a band of BAND (8) rows over the whole width (farther than
.45 mm from the middle), and for a control those of bands of columns. Printed: spread of the slow part (root of the covariance of bands 160 to 320 um apart), rows and columns, and the likeness of the two layers' bands. /opt/vml."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
AGAIN = ("good062", "good074", "good077", "good053", "good068"); BAND = int(os.environ.get("BAND", 8))
NAMES = ["mean", "contrast", "finest x", "finest y", "28-52", "52-95", "95-180", "black", "low 25%", "top 5%"]


def maps(p):
    g = lambda a, b: nd.gaussian_filter(p, a / 10 / (2 * np.pi) * 1.2, mode="reflect") - nd.gaussian_filter(p, b / 10 / (2 * np.pi) * 1.2, mode="reflect")
    dx = np.zeros_like(p); dy = np.zeros_like(p); dx[:, 1:-1] = p[:, 1:-1] - (p[:, 2:] + p[:, :-2]) / 2; dy[1:-1] = p[1:-1] - (p[2:] + p[:-2]) / 2
    return dx ** 2, dy ** 2, g(28, 52) ** 2, g(52, 95) ** 2, g(95, 180) ** 2


def bands(p):
    n = p.shape[0]; yy, xx = np.indices(p.shape); use = np.hypot(yy - n / 2, xx - n / 2) > 45; use[:3] = use[-3:] = False; use[:, :3] = use[:, -3:] = False; M = maps(p); out = []
    for k in range(n // BAND):
        w = np.zeros_like(use); w[k * BAND:(k + 1) * BAND] = True; w &= use; v = p[w]; m = v.mean() + 1e-6; out.append([np.log(m), np.log(v.std() / m), *[.5 * np.log(a[w].mean() / m ** 2) for a in M], np.log((v < .04).mean() + .02), np.percentile(v, 25) / m, np.log(np.percentile(v, 95) / m)])
    return np.array(out)


def one(f):
    up = f.replace("_deep.png", "_superficial.png"); up = up if os.path.exists(up) else f.replace("_deep.png", ".png"); r = []
    for x in (up, f): p = np.asarray(Image.open(x).convert("L"), float) / 255; r.append([bands(p), bands(p.T)])
    return np.array(r)  # layer, way, band, number


def main():
    with Pool(4, initializer=os.setsid) as pool: G = {a.split("=", 1)[0]: np.array(pool.map(one, [f for f in sorted(glob.glob(a.split("=", 1)[1])) if not any(k in f for k in AGAIN)], chunksize=2)) for a in sys.argv[1:]}
    um = BAND * 10; near = [l for l in range(1, 60) if 160 <= l * um <= 320]; far = [l for l in range(1, 60) if 1200 <= l * um <= 1800]
    for li, layer in enumerate(("upper", "deep")):
        print(f"== {layer}: slow spread of the bands of rows / of columns; whole spread of rows"); print(f"{'':10s}" + "".join(f"{n:>26s}" for n in G))
        for j, nm in enumerate(NAMES):
            line = f"{nm:10s}"
            for n, g in G.items():
                s = []
                for way in (0, 1):
                    z = g[:, li, way, :, j]; z = z - z.mean(0); z = z - z.mean(1, keepdims=True); c = lambda L: np.mean([(z[:, l:] * z[:, :-l]).mean() for l in L]); v = c(near) - c(far); s.append(np.sign(v) * abs(v) ** .5)
                    if way == 0: tot = z.std()
                line += f"   {s[0]:6.3f} /{s[1]:6.3f} ;{tot:6.3f}"
            print(line)
    print("== likeness of the two layers' bands (rows / columns), bands smoothed over 3"); print(f"{'':10s}" + "".join(f"{n:>26s}" for n in G))
    for j, nm in enumerate(NAMES):
        line = f"{nm:10s}"
        for n, g in G.items():
            s = []
            for way in (0, 1): z = g[:, :, way, :, j]; z = z - z.mean(0); z = nd.uniform_filter1d(z, 3, axis=2); z = z - z.mean(2, keepdims=True); each = (z[:, 0] * z[:, 1]).mean(1) / np.sqrt((z[:, 0] ** 2).mean() * (z[:, 1] ** 2).mean()); s += [each.mean(), each.std(ddof=1) / len(each) ** .5]
            line += f"  {s[0]:+5.2f} ({s[1]:.2f}) /{s[2]:+5.2f} ({s[3]:.2f})"
        print(line)
    if os.environ.get("OUT"): np.savez(os.environ["OUT"], names=np.array(NAMES), **G)


if __name__ == "__main__": main()
