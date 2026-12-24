"""Do the fine threads run into a larger vessel at a slant, on both sides towards the same end, like the barbs of a feather? Vessels of 25 um and more in runs of
at least 200 um; beside each wall the threads from 25 to 90 um outside it: phi the angle from the direction of the vessel, turned so that a feather has one sign on
both sides. For every run: slant = mean of sin 2 phi over both sides (0 no feather, +-0.87 at 30 or 60 degrees), one-sidedness = the same of each side by itself,
and across = mean of -cos 2 phi (1 square to the vessel, -1 along it). Printed: the root mean square of slant over the runs less what chance gives (sides paired at random),
the correlation of the two sides, and the spread of `across` over runs.   python feather.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from skimage.feature import structure_tensor
from skimage.morphology import skeletonize
from by_rim import centre
from curl import ordered
from uneven import at_the_tissue, grey, reference
Z = 3; UM = 10 / Z


def feather(path, least=200.0, near=25.0, far=90.0):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.zoom(nd.binary_dilation(centre(p), iterations=3).astype(float), Z, order=0) > 0.5
    q = nd.zoom(p, Z, order=3); soft = nd.gaussian_filter(q, 1.0 * Z)
    wide = nd.binary_opening(soft > 140, structure=np.ones((3, 3)), iterations=int(0.75 * Z))
    # directions of the net without the wide vessels
    net = np.where(nd.binary_dilation(wide, iterations=int(12 / UM)), np.nan, nd.gaussian_filter(q, 0.6 * Z)); fill = np.nanmean(net); g = np.where(np.isfinite(net), net, fill)
    rr, rc, cc = structure_tensor(g, sigma=1.2 * Z, order="rc")
    ax, ay = cc - rr, -2 * rc  # gradient along x is thread along y
    strength = np.hypot(ax, ay)  # thread direction theta (from +x towards +row): cos2t = -(cc-rr)/s, sin2t = -2rc/s
    c2, s2 = -(cc - rr), -2 * rc
    line = skeletonize(nd.binary_closing(wide, iterations=2)); line &= ~out
    n = nd.convolve(line.astype(int), np.ones((3, 3), int)) - 1
    lab, _ = nd.label(line & ~nd.binary_dilation(line & (n >= 3), iterations=4), np.ones((3, 3)))
    away, idx = nd.distance_transform_edt(~wide, return_indices=True); away = away * UM
    runs = []
    for i, box in enumerate(nd.find_objects(lab), 1):
        pix = np.argwhere(lab[box] == i)
        if len(pix) * UM < least:
            continue
        c = ordered(pix)
        if c is None:
            continue
        c = nd.gaussian_filter1d((c + (box[0].start, box[1].start)).astype(float), 60 / 2.355 / UM, axis=0, mode="nearest")
        at = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))] * UM; s = np.arange(0, at[-1], 5.0)
        if len(s) < 40:
            continue
        f = np.stack([np.interp(s, at, c[:, k]) for k in (0, 1)], 1); t = np.gradient(f, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; m = np.stack([-t[:, 1], t[:, 0]], 1)
        sides = []
        for sign in (-1, 1):
            C, S, W = 0.0, 0.0, 0.0
            for r in np.arange(20, 130, 5.0) / UM:
                y, x = (f + sign * r * m).T; yi, xi = np.round(y).astype(int), np.round(x).astype(int)
                ok = (yi >= 0) & (yi < q.shape[0]) & (xi >= 0) & (xi < q.shape[1]); yi, xi, tt = yi[ok], xi[ok], t[ok]
                keep = (away[yi, xi] > near) & (away[yi, xi] < far) & ~out[yi, xi]; yi, xi, tt = yi[keep], xi[keep], tt[keep]
                if not len(yi):
                    continue
                a = 2 * np.arctan2(tt[:, 0], tt[:, 1]); w = strength[yi, xi] + 1e-9
                C += (c2[yi, xi] * np.cos(a) + s2[yi, xi] * np.sin(a)).sum(); S += sign * (s2[yi, xi] * np.cos(a) - c2[yi, xi] * np.sin(a)).sum(); W += w.sum()
            sides.append((C / (W + 1e-9), S / (W + 1e-9), W))
        if min(sides[0][2], sides[1][2]) > 0:
            runs.append((sides[0][0], sides[1][0], sides[0][1], sides[1][1], at[-1]))
    return np.array(runs)


if __name__ == "__main__":
    print(f"{'':12s} runs | slant of both sides together, rms | product of the two sides (mean) | rms of one side | across: mean, spread over runs")
    keep = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); r = feather(path); keep.setdefault("sim" if n[0] in "ew" else "real", []).append(r)
        print(f"{n:12s} {len(r):4d} | {np.sqrt(np.mean((0.5 * (r[:, 2] + r[:, 3])) ** 2)):.3f} | {np.mean(r[:, 2] * r[:, 3]):+.4f} | {np.sqrt(np.mean(r[:, 2:4] ** 2)):.3f} | {-r[:, :2].mean():+.3f} {r[:, :2].std():.3f}")
    for k, v in keep.items():
        r = np.concatenate(v); boot = [np.mean((r[:, 2] * r[:, 3])[np.random.default_rng(i).integers(0, len(r), len(r))]) for i in range(500)]
        print(f"{k:12s} {len(r):4d} | {np.sqrt(np.mean((0.5 * (r[:, 2] + r[:, 3])) ** 2)):.3f} | {np.mean(r[:, 2] * r[:, 3]):+.4f} (sd {np.std(boot):.4f}) | {np.sqrt(np.mean(r[:, 2:4] ** 2)):.3f} | {-r[:, :2].mean():+.3f} {r[:, :2].std():.3f}")
