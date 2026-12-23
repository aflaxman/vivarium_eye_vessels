"""How much the fine threads of a place run one way: the coherence of their directions in windows of 40, 70 and 110 um, as
quantiles over the picture without its wide vessels, and how far along itself a direction holds.
python streams.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from by_rim import centre
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Q = (0.1, 0.25, 0.5, 0.75, 0.9, 0.97)


def streams(path):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.binary_dilation(centre(p), iterations=4)
    wide = nd.binary_opening(nd.gaussian_filter(p, 0.8) > 185, iterations=1, structure=np.ones((3, 3)))
    wide = nd.binary_dilation(wide, iterations=2)
    use = (~(out | wide)).astype(float)
    # directions by oriented lines: energy of second derivatives along 16 ways
    n = p.shape[0]; f = np.fft.fftfreq(n); fy, fx = np.meshgrid(f, f, indexing="ij")
    med = np.where(use > 0, p, np.nan); fill = np.where(use > 0, p, np.nanmean(med))
    F = np.fft.fft2(fill - fill.mean())
    r = np.hypot(fx, fy); r[0, 0] = 1
    band = np.exp(-(np.log(r * 3.3) ** 2) / (2 * 0.35**2)); band[0, 0] = 0
    th = np.arctan2(fy, fx)
    L = 16; E = []
    for k in range(L):
        a = np.pi * k / L
        off = 0.5 * np.angle(np.exp(2j * (th - a)))
        E.append(np.abs(np.fft.ifft2(F * band * np.exp(-(off**2) / (2 * np.radians(14) ** 2)) * (np.cos(th - a) > 0) * 2)) ** 2)
    E = np.array(E)
    z = (E * np.exp(2j * np.pi * np.arange(L) / L)[:, None, None]).sum(0); s = E.sum(0)
    res = {}
    for w in (4.0, 7.0, 11.0):
        num = nd.gaussian_filter((z * use).real, w) + 1j * nd.gaussian_filter((z * use).imag, w)
        den = nd.gaussian_filter(s * use, w)
        ok = (nd.gaussian_filter(use, w) > 0.55) & (use > 0)
        c = np.abs(num) / np.maximum(den, 1e-9)
        res[w] = np.quantile(c[ok], Q)
    return res


if __name__ == "__main__":
    print(f"{'':10s} " + " | ".join(f"window {10 * w:.0f} um: " + " ".join(f"p{int(100 * q):02d} " for q in Q) for w in (4, 7, 11)))
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        r = streams(path)
        print(f"{n:10s} " + " |               ".join(" ".join(f"{v:.2f}" for v in r[w]) for w in (4.0, 7.0, 11.0)))
