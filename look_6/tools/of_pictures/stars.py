"""stars.py NAME=GLOB ... : gathering places, found by one rule in every deep picture. The score of a place: how closely the lines about it, 40 to 250 um away, point to it (1 all of them, 0 as many across as along). Counts places whose score is a local maximum above 0.3, 0.4, 0.5; for those above 0.35 how many of 12 sectors have lines that point there, how many bright lines cross a circle of 80 and of 150 um about them, and how bright the middle is."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import label


def zone(im):
    s = nd.gaussian_filter(im, 6); yy, xx = np.mgrid[:300, :300]; mid = np.hypot(yy - 149.5, xx - 149.5) < 60
    lo, hi = np.percentile(s[mid], 5), np.median(s[np.hypot(yy - 149.5, xx - 149.5) > 90])
    dark = s < (lo + hi) / 2; lab = label(dark); ids = lab[mid]; ids = ids[ids > 0]
    dark = nd.binary_fill_holes(lab == np.bincount(ids).argmax()); dark = nd.binary_opening(dark, iterations=5); lab = label(dark)
    return lab == np.bincount(lab[lab > 0]).argmax()


R = 30; ky, kx = np.mgrid[-R:R + 1, -R:R + 1]; kr = np.hypot(ky, kx); kphi = np.arctan2(ky, kx)


def field(im, body):
    f = nd.gaussian_filter(im, 0.8); gy, gx = np.gradient(f)
    J = [nd.gaussian_filter(q, 1.2) for q in (gx * gx, gy * gy, gx * gy)]
    z = -((J[0] - J[1]) + 2j * J[2]); a = np.abs(z); return z / np.maximum(a, 1e-9), np.sqrt(a) * body


def measure(p, inner=4, outer=25):
    im = np.asarray(Image.open(p).convert("L")).astype(float); valid = np.ones(im.shape, bool); valid[:36, :36] = False
    d = nd.distance_transform_edt(~zone(im)) * 0.01; body = (d > 0) & valid; m0 = im[(d > 0.1) & valid].mean()
    u, w = field(im, body)
    K = np.exp(-(kr / 14.0) ** 2) * (kr >= inner) * (kr <= outer)
    ker = K * np.exp(-2j * kphi)
    # correlation: sum over q of w u (q) conj(e^{2i phi(q - p)})
    num = nd.correlate((w * u).real, ker.real, mode="constant") - nd.correlate((w * u).imag, ker.imag, mode="constant")
    den = nd.correlate(w, K, mode="constant"); full = nd.correlate(body.astype(float), K, mode="constant") / K.sum()
    s = np.where(full > 0.6, num / np.maximum(den, 1e-9), 0); s = nd.gaussian_filter(s, 1.0)
    top = (s == nd.maximum_filter(s, 21)) & (s > 0.2) & (d > 0.03)
    r = {"score_sd": s[(d > 0.1) & (full > 0.9)].std(), "score_p99": np.percentile(s[(d > 0.1) & (full > 0.9)], 99), "score_p1": np.percentile(s[(d > 0.1) & (full > 0.9)], 1)}
    pts = np.argwhere(top); val = s[top]; o = np.argsort(-val); pts, val = pts[o], val[o]
    for t in (0.25, 0.3, 0.35, 0.4, 0.5): r[f"places>{t}"] = int((val > t).sum())
    r["best"] = val[0] if len(val) else 0; r["third"] = val[2] if len(val) > 2 else 0; r["sixth"] = val[5] if len(val) > 5 else 0; r["tenth"] = val[9] if len(val) > 9 else 0
    big = nd.gaussian_filter(im, 0.7); sect, c8, c15, mid, near_rim = [], [], [], [], []
    for (y, x), v in list(zip(pts, val))[:8]:
        q = (np.hypot(*(np.indices(im.shape) - np.array([[[y]], [[x]]]))));
        yy, xx = np.indices(im.shape); phi = np.arctan2(yy - y, xx - x); on = (q >= inner) & (q <= 20) & body
        c = (u * np.exp(-2j * phi)).real; k = np.floor((phi + np.pi) / (2 * np.pi) * 12).astype(int) % 12
        S = [np.sum((w * c)[on & (k == j)]) / max(np.sum(w[on & (k == j)]), 1e-9) for j in range(12)]; sect.append(sum(q_ > 0.35 for q_ in S))
        for rad, to in ((8, c8), (15, c15)):
            a = np.linspace(0, 2 * np.pi, 720, endpoint=False); prof = nd.map_coordinates(big, [y + rad * np.sin(a), x + rad * np.cos(a)], order=1, mode="constant")
            up = prof > 1.6 * m0; to.append(int(np.sum(up & ~np.roll(up, 1))))
        mid.append(im[max(y - 2, 0):y + 3, max(x - 2, 0):x + 3].mean() / m0); near_rim.append(d[y, x])
    r["sectors_of_12"] = np.mean(sect); r["lines_at_80um"] = np.mean(c8); r["lines_at_150um"] = np.mean(c15); r["middle_bright"] = np.mean(mid); r["mm_from_rim"] = np.median(near_rim)
    return r


sets = []
for a in sys.argv[1:]:
    n, g = a.split("="); files = sorted(q for h in g.split(",") for q in glob.glob(h)); sets.append((n, [measure(p) for p in files]))
print(f"{'':18s}" + "".join(f"{n[:9]:>10s}" for n, _ in sets))
for k in sets[0][1][0]: print(f"{k:18s}" + "".join(f"{np.mean([q[k] for q in v]):10.3f}" for _, v in sets))
