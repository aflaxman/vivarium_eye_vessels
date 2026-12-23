"""The grain of the dark centre by the distance from its edge: mean grey and share of blacks; and the spectrum of the grain (share of its
variance by the length of a wave), along rows and along columns; and what the darkest gaps outside have. python inside.py NAME=PIC ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from by_rim import centre
from uneven import at_the_tissue, grey, reference
E = [1.5, 3, 5, 7.5, 10, 13, 17, 22, 30]
W = [(2.0, 2.6), (2.6, 3.3), (3.3, 4.3), (4.3, 6), (6, 10), (10, 30)]


def inside(path):
    p = at_the_tissue(grey(path), reference).astype(float); m = centre(p)
    d = nd.distance_transform_edt(m)
    rows = [(p[(d > a) & (d <= b)].mean(), (p[(d > a) & (d <= b)] < 4).mean(), ((d > a) & (d <= b)).sum()) if ((d > a) & (d <= b)).sum() > 20 else (np.nan, np.nan, 0) for a, b in zip(E[:-1], E[1:])]
    cy, cx = (int(round(v)) for v in nd.center_of_mass(d > 0.5 * d.max())); h = 16
    q = p[cy - h : cy + h, cx - h : cx + h]; q = q - nd.gaussian_filter(q, 6)
    w = np.hanning(2 * h)[:, None] * np.hanning(2 * h)[None]
    s = np.abs(np.fft.fft2(q * w)) ** 2; f = np.fft.fftfreq(2 * h); fy, fx = np.meshgrid(f, f, indexing="ij"); r = np.hypot(fx, fy)
    share = [s[(r > 1 / b) & (r <= 1 / a)].sum() / s[r > 0].sum() for a, b in W]
    flat = s[np.abs(fx) < np.abs(fy)].sum() / s.sum()
    gaps = np.percentile(p[(nd.distance_transform_edt(~m) > 3) & (nd.distance_transform_edt(~m) < 15)], (5, 15, 30))
    return rows, share, flat, gaps


if __name__ == "__main__":
    print("um inside the edge:  " + " ".join(f"{10 * a:3.0f}-{10 * b:3.0f}" for a, b in zip(E[:-1], E[1:])) + " | share of the grain by wave (px) " + " ".join(f"{a}-{b}" for a, b in W) + " | across rows | gaps p5 p15 p30")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); r, s, flat, gaps = inside(path)
        print(f"{n:9s} grey          " + " ".join(f"{v[0]:7.1f}" for v in r) + " | " + " ".join(f"{v:7.2f}" for v in s) + f" | {flat:.2f} | " + " ".join(f"{v:.0f}" for v in gaps))
        print(f"{'':9s} black         " + " ".join(f"{v[1]:7.2f}" for v in r))
