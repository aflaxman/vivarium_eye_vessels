"""Over what distance the fine lines of a picture keep their direction.

The direction at every pixel comes from the structure tensor of the picture between 18 and 70 um (greys
matched on the tissue, wide vessels and the surroundings of the dark centre left out), softened over
25 um. C(r) is the mean of cos 2(a - b) over pairs of pixels r apart, weighted by how much each is of
one mind; and the same against the direction round the dark centre (round) and against that of the
nearest wide vessel (along: 1 parallel to it, -1 square to it) by distance from it.

    python turning.py NAME=PICTURE ...
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES

LAGS = (5, 8, 12, 16, 20, 30, 40, 60, 80)


def turning(raw, barred=None):
    p = np.minimum(at_the_tissue(raw, reference).astype(float) / 255.0, 0.7)
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    wide = ndimage.gaussian_filter(at_the_tissue(raw, reference) / 255.0, 2.0) > 0.52
    wide = ndimage.binary_opening(wide, iterations=1)
    bad = (d < 14) | ndimage.binary_dilation(wide, iterations=4)
    if barred is not None:
        x0, y0, x1, y1 = barred; bad[y0:y1, x0:x1] = True
    ok = ~bad
    ok[:4] = ok[-4:] = False; ok[:, :4] = ok[:, -4:] = False
    q = ndimage.gaussian_filter(p, 0.8) - ndimage.gaussian_filter(p, 3.0)
    gy, gx = np.gradient(q)
    s = 2.5
    m = ndimage.gaussian_filter(ok.astype(float), s)
    jxx, jyy, jxy = (ndimage.gaussian_filter(np.where(ok, v, 0.0), s) / np.maximum(m, 1e-3) for v in (gx * gx, gy * gy, gx * gy))
    # the direction of the lines is square to the gradient
    z = -((jxx - jyy) + 2j * jxy) / np.maximum(jxx + jyy, 1e-12)
    z = np.where(ok & (m > 0.6), z, 0.0)
    w = np.abs(z)
    out = {"local": float((w[ok]).mean())}
    n = 512
    F = np.fft.fft2(z, (n, n)); W = np.fft.fft2(w, (n, n))
    c = np.fft.ifft2(F * np.conj(F)).real; v = np.fft.ifft2(W * np.conj(W)).real
    yy, xx = np.meshgrid(np.fft.fftfreq(n, 1 / n), np.fft.fftfreq(n, 1 / n), indexing="ij")
    r = np.hypot(yy, xx)
    for lag in LAGS:
        ring = np.abs(r - lag) < max(1.0, 0.1 * lag)
        out[f"C{lag * 10}"] = float(c[ring].sum() / v[ring].sum())
    # round the centre
    iy, ix = ndimage.center_of_mass(zone)
    yy, xx = np.mgrid[: raw.shape[0], : raw.shape[1]]
    turn = np.arctan2(yy - iy, xx - ix) + np.pi / 2
    e = np.exp(2j * turn)
    for a, b in ((14, 30), (30, 60), (60, 110)):
        ring = ok & (d >= a) & (d < b)
        out[f"round {a}-{b}"] = float((z * np.conj(e)).real[ring].sum() / w[ring].sum())
    # against the nearest wide vessel
    dist, near = ndimage.distance_transform_edt(~wide, return_indices=True)
    ty, tx = np.gradient(ndimage.gaussian_filter(wide.astype(float), 2.5))
    # its direction from its own structure tensor
    ax = [ndimage.gaussian_filter(v, 4.0) for v in (tx * tx, ty * ty, tx * ty)]
    u = -((ax[0] - ax[1]) + 2j * ax[2]) / np.maximum(ax[0] + ax[1], 1e-12)
    u = u / np.maximum(np.abs(u), 1e-9)
    of = u[near[0], near[1]]
    for a, b in ((4, 8), (8, 14), (14, 24)):
        ring = ok & (dist >= a) & (dist < b)
        out[f"along {a}-{b}"] = float((z * np.conj(of)).real[ring].sum() / max(w[ring].sum(), 1e-9))
    return out


if __name__ == "__main__":
    rows = {n: turning(grey(str(p)), b) for n, (p, b) in PICTURES.items()}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); rows[n] = turning(grey(path))
    print(f"{'':14s}" + "".join(f"{n[:8]:>9s}" for n in rows))
    for k in rows["sacconi"]:
        print(f"{k:14s}" + "".join(f"{rows[n][k]:9.3f}" for n in rows))
