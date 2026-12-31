"""middle_shape.py NAME=PATTERN ... : the outline of the dark middle of deep pictures (the piece about the centre where the fine contrast lies under half of its median beyond 1 mm, as in edge_profile.py): area, width over height, axis ratio and direction of the ellipse of the same moments, how far its middle lies from the picture's, solidity (area over that of the convex hull), roughness (sd of the radius about a smooth outline of the harmonics 0 to 2, over the mean radius), power of the harmonics 3 to 8, and the share of the rim that is open. Median and spread, z of the difference; with EACH=1 a line for every picture."""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
y, x = np.mgrid[:300, :300]; R = np.hypot(x - 149.5, y - 149.5) * .01; AGAIN = ("good062", "good074", "good077", "good053", "good068")


def mask_of(p, s=6, k=.5):
    a = np.asarray(Image.open(p).convert("L"), float); f = (nd.gaussian_filter(a, .7) - nd.gaussian_filter(a, 2.8)) ** 2; c = np.sqrt(nd.gaussian_filter(f, s)); far = (R > 1.0) & (R < 1.45); m = c < k * np.median(c[far]); lab, n = nd.label(m); l = lab[130:170, 130:170]; l = l[l > 0]
    return nd.binary_fill_holes(lab == np.bincount(l).argmax()) if len(l) else None


def one(p):
    m = mask_of(p)
    if m is None: return None
    yy, xx = np.nonzero(m); cy, cx = yy.mean(), xx.mean(); C = np.cov(np.vstack([xx, yy])); w, v = np.linalg.eigh(C); hull = ConvexHull(np.c_[xx, yy]).volume; t = np.linspace(-np.pi, np.pi, 181)[:-1]; r = np.array([nd.map_coordinates(m.astype(float), [cy + np.arange(0, 140, .5) * np.sin(a), cx + np.arange(0, 140, .5) * np.cos(a)], order=1).cumsum() for a in t]); rad = r[:, -1] * .5 * 10
    F = np.fft.rfft(rad) / len(rad); amp = 2 * np.abs(F) / F[0].real; ang = np.degrees(np.arctan2(v[1, 1], v[0, 1])); ang = (ang + 90) % 180 - 90
    return [m.sum() * 1e-4, (np.ptp(xx) + 1) / (np.ptp(yy) + 1), np.sqrt(w[1] / w[0]), abs(ang), np.hypot(cx - 149.5, cy - 149.5) * 10, m.sum() / hull, amp[1], amp[2], amp[3], np.sqrt((amp[3:9] ** 2).sum()), np.sqrt((amp[9:20] ** 2).sum()), np.cos(2 * np.radians(ang)) * (np.sqrt(w[1] / w[0]) - 1)]


NAMES = ["area mm2", "width / height", "axis ratio", "|direction of the long axis|", "middle off, um", "solidity", "harmonic 1", "harmonic 2", "harmonic 3", "harmonics 3-8", "harmonics 9-19", "stretch along x"]
if __name__ == "__main__":
    fam = {}
    for a in sys.argv[1:]: n, p = a.split("=", 1); fs = [f for f in sorted(glob.glob(p)) if not any(k in f for k in AGAIN)]; v = [one(f) for f in fs]; fam[n] = (np.array([q for q in v if q]), [os.path.basename(f) for f, q in zip(fs, v) if q])
    first = next(iter(fam)); A = fam[first][0]; print(f"{'':30s}" + "".join(f"{n[:14] + ' ' + str(len(v[0])):>24s}" for n, v in fam.items()))
    for j, w in enumerate(NAMES): print(f"{w:30s}" + "".join(f"{np.median(v[0][:, j]):9.3f} ({v[0][:, j].std(ddof=1):.3f})" + (f"{(v[0][:, j].mean() - A[:, j].mean()) / A[:, j].std(ddof=1):+6.1f}" if n != first else "      ") for n, v in fam.items()))
    if os.environ.get("EACH"):
        for n, (v, f) in fam.items():
            if n != first: [print(n, k[:18], " ".join(f"{q:7.2f}" for q in row)) for k, row in zip(f, v)]
