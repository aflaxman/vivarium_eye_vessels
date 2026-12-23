"""How combed the fine lines of a picture are: in windows of 0.32 mm, of the structure between 25 and
70 um, how much lies in one direction and how much in one pair of peaks of its spectrum.

    python combed.py NAME=PICTURE ...
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES


def combed(raw, barred=None, side=32, step=8):
    p = at_the_tissue(raw, reference).astype(float) / 255.0
    p = np.minimum(p, 0.75)
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    wide = ndimage.gaussian_filter(at_the_tissue(raw, reference) / 255.0, 2.0) > 0.52
    wide = ndimage.binary_dilation(ndimage.binary_opening(wide, iterations=1), iterations=2)
    bad = (d < 12) | wide
    if barred is not None:
        x0, y0, x1, y1 = barred
        bad[y0:y1, x0:x1] = True
    ok = ~bad
    mean = ndimage.gaussian_filter(np.where(ok, p, 0.0), 6.0) / np.maximum(ndimage.gaussian_filter(ok.astype(float), 6.0), 1e-3)
    q = np.where(ok, p - mean, 0.0)
    y, x = np.mgrid[:side, :side] - (side - 1) / 2
    hann = np.cos(np.pi * x / side) ** 2 * np.cos(np.pi * y / side) ** 2
    n = 64
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing="ij")
    f, a = np.hypot(fx, fy), np.arctan2(fy, fx)
    band = (f > 1 / 7.0) & (f < 1 / 2.4)
    order, peak = [], []
    for i in range(0, raw.shape[0] - side, step):
        for j in range(0, raw.shape[1] - side, step):
            m = ok[i : i + side, j : j + side]
            if (m * hann).sum() < 0.80 * hann.sum():
                continue
            s = np.abs(np.fft.fft2(q[i : i + side, j : j + side] * hann, (n, n))) ** 2 * band
            total = s.sum()
            order.append(np.abs((s * np.exp(2j * a)).sum()) / total)
            soft = ndimage.gaussian_filter(np.fft.fftshift(s), 1.6)
            peak.append(2.0 * soft.max() / total * (2 * np.pi * 1.6**2 * 2))
    order, peak = np.array(order), np.array(peak)
    return [len(order), order.mean(), *np.quantile(order, (0.5, 0.75, 0.9)), peak.mean(), *np.quantile(peak, (0.5, 0.75, 0.9))]


if __name__ == "__main__":
    print(f"{'':14s}{'windows':>9s}" + "".join(f"{h:>9s}" for h in ("order", "q50", "q75", "q90", "peak", "q50", "q75", "q90")))
    for n, (path, barred) in PICTURES.items():
        print(f"{n:14s}" + "".join(f"{v:9.3f}" for v in combed(grey(str(path)), barred)))
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        print(f"{n:14s}" + "".join(f"{v:9.3f}" for v in combed(grey(path))))
