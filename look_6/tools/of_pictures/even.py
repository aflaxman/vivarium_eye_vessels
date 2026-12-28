"""even.py NAME=GLOB ... : what readers call combing and evenness, measured on deep pictures of 300 px and 3 mm. One line a set (median over its pictures; the published ones each by itself)."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from skimage.measure import label
R = np.array([0.02, 0.04, 0.06, 0.08, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5])


def ac(a, b, valid):
    """autocorrelation sums over pairs of valid places, by zero-filled transforms"""
    n = [2 * s for s in a.shape]
    f = lambda q: np.fft.fft2(np.where(valid, q, 0), n)
    return np.fft.ifft2(f(a) * np.conj(f(b)))


def radial(m, um_px=0.01):
    n0, n1 = m.shape
    y, x = np.fft.fftfreq(n0) * n0, np.fft.fftfreq(n1) * n1
    return np.hypot(*np.meshgrid(y, x, indexing="ij")) * um_px


def measure(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float)
    assert im.shape == (300, 300), im.shape
    valid = np.ones(im.shape, bool); valid[:36, :36] = False
    s = nd.gaussian_filter(im, 6)
    yy, xx = np.mgrid[:300, :300]; mid = np.hypot(yy - 149.5, xx - 149.5) < 60
    lo, hi = np.percentile(s[mid], 5), np.median(s[np.hypot(yy - 149.5, xx - 149.5) > 90])
    dark = s < (lo + hi) / 2; lab = label(dark); ids = lab[mid]; ids = ids[ids > 0]
    dark = nd.binary_fill_holes(lab == np.bincount(ids).argmax())
    dark = nd.binary_opening(dark, iterations=5); lab = label(dark); dark = lab == np.bincount(lab[lab > 0]).argmax()
    d = nd.distance_transform_edt(~dark) * 0.01
    out = (d > 0) & valid
    r = {}
    r["zone_mm2"] = dark.sum() * 1e-4
    body = out & (d > 0.1); m0 = im[body].mean()
    for a, b in ((0, 0.1), (0.1, 0.2), (0.2, 0.35), (0.35, 0.5), (0.5, 0.75), (0.75, 1.0), (1.0, 1.5)):
        q = out & (d > a) & (d <= b)
        r[f"mean_{a}"] = im[q].mean() / m0; r[f"p95_{a}"] = np.percentile(im[q], 95) / m0; r[f"cv_{a}"] = im[q].std() / im[q].mean()
    # patches: spread of the local mean, and of the local spread
    w = body.astype(float)
    for sg in (5, 10, 20):
        g = nd.gaussian_filter(np.where(body, im, 0), sg) / np.maximum(nd.gaussian_filter(w, sg), 1e-6)
        g2 = nd.gaussian_filter(np.where(body, im * im, 0), sg) / np.maximum(nd.gaussian_filter(w, sg), 1e-6)
        ok = body & (nd.gaussian_filter(w, sg) > 0.7)
        r[f"patch_{sg}"] = g[ok].std() / g[ok].mean(); sd = np.sqrt(np.maximum(g2 - g * g, 0)); r[f"patchsd_{sg}"] = sd[ok].std() / sd[ok].mean()
    # directions: a tensor over 15 um, then how far two places agree
    f = nd.gaussian_filter(im, 0.8); gy, gx = np.gradient(f)
    J = [nd.gaussian_filter(q, 1.5) for q in (gx * gx, gy * gy, gx * gy)]
    z = (J[0] - J[1]) + 2j * J[2]; amount = np.abs(z); u = z / np.maximum(amount, 1e-9); w = np.sqrt(amount)
    w = np.where(body, w / w[body].mean(), 0)
    num = np.real(ac(w * u, w * u, body)); den = np.real(ac(w + 0j, w + 0j, body)); rad = radial(num)
    c = [num[(rad > a - 0.005) & (rad <= a + 0.005)].sum() / den[(rad > a - 0.005) & (rad <= a + 0.005)].sum() for a in R]
    for a, q in zip(R, c): r[f"dir_{a}"] = q
    # lines: ridges of the picture, brightness along and between them
    big = np.asarray(Image.fromarray(im.astype(np.float32)).resize((900, 900), Image.BICUBIC)); b = nd.gaussian_filter(big, 2.0)
    H = [nd.gaussian_filter(big, 3.0, order=o) for o in ((2, 0), (0, 2), (1, 1))]
    t = np.sqrt(((H[0] - H[1]) / 2) ** 2 + H[2] ** 2); l2 = (H[0] + H[1]) / 2 - t
    ok = np.kron(body, np.ones((3, 3), bool)); ridge = (-l2 > 0) & ok
    ridge &= -l2 > np.percentile(-l2[ok], 65)
    sk = skeletonize(ridge); nb = nd.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - 1
    cut = sk & (nb <= 2); lab = label(cut, connectivity=2); n = np.bincount(lab.ravel()); long = np.flatnonzero(n >= 30); long = long[long > 0]
    r["piece_mm"] = np.average(n[1:], weights=n[1:]) / 300
    val = b / m0; means, cvs = [], []
    for k in long: q = val[lab == k] if len(long) < 0 else None
    idx = nd.labeled_comprehension(val, lab, long, lambda v: v.mean(), float, 0); sdv = nd.labeled_comprehension(val, lab, long, lambda v: v.std(), float, 0)
    r["between_lines_cv"] = idx.std() / idx.mean(); r["along_a_line_cv"] = np.median(sdv / idx)
    on = val[sk & ok]; r["ridge_p90_p50"] = np.percentile(on, 90) / np.percentile(on, 50); r["ridge_p50_p10"] = np.percentile(on, 50) / np.percentile(on, 10)
    # bright pieces: connected parts of the skeleton where it is bright
    for q in (1.5, 2.0):
        lb = label(sk & (val > q), connectivity=2); nn = np.bincount(lb.ravel())[1:]; nn = nn[nn >= 6]; r[f"bright_piece_{q}"] = np.average(nn, weights=nn) / 300 if len(nn) else 0
        r[f"bright_share_{q}"] = (sk & (val > q)).sum() / sk.sum()
    return r


sets = []
for a in sys.argv[1:]:
    n, g = a.split("="); files = sorted(q for h in g.split(",") for q in glob.glob(h)); sets.append((n, [measure(p) for p in files]))
print(f"{'':18s}" + "".join(f"{n[:9]:>10s}" for n, _ in sets)); print(f"{'pictures':18s}" + "".join(f"{len(v):10d}" for _, v in sets))
for k in sets[0][1][0]: print(f"{k:18s}" + "".join(f"{np.median([q[k] for q in v]):10.3f}" for _, v in sets))
