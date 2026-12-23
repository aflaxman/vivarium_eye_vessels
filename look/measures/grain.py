"""The grain of the dark centre: correlation of the raw greys along rows and columns at 1 to 14 px,
the spectrum along rows and columns, and the greys.   python grain.py NAME=PICTURE ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import belt, grey, PICTURES


def grain(raw):
    zone = belt.zone_of(raw)
    inner = ndimage.binary_erosion(zone, iterations=4)
    r = raw.astype(float); r = np.where(inner, r - r[inner].mean(), 0.0)
    F = np.fft.fft2(r, (128, 128)) if min(raw.shape) < 128 else None
    n = 512
    c = np.fft.ifft2(np.abs(np.fft.fft2(r, (n, n))) ** 2).real
    m = np.fft.ifft2(np.abs(np.fft.fft2(inner.astype(float), (n, n))) ** 2).real
    k = c / np.maximum(m, 30.0); k = k / k[0, 0]
    z = raw[inner].astype(float)
    return [k[0, j] for j in (1, 2, 3, 4, 6, 8, 11, 14)] + [k[j, 0] for j in (1, 2, 3, 4, 6)] + [k[1, 1], k[1, 4], k[2, 2]], z


if __name__ == "__main__":
    print(f"{'':10s}" + "".join(f"{h:>7s}" for h in [f"r{j}" for j in (1, 2, 3, 4, 6, 8, 11, 14)] + [f"c{j}" for j in (1, 2, 3, 4, 6)] + ["d11", "d14", "d22"]) + "   mean   sd  skew share0")
    rows = [(n, grey(str(p))) for n, (p, b) in PICTURES.items()] + [(g.split("=", 1)[0], grey(g.split("=", 1)[1])) for g in sys.argv[1:]]
    for n, raw in rows:
        v, z = grain(raw)
        print(f"{n:10s}" + "".join(f"{x:7.3f}" for x in v) + f" {z.mean():6.1f} {z.std():5.1f} {((z - z.mean()) ** 3).mean() / z.std() ** 3:5.2f} {(z == 0).mean():5.2f}")
