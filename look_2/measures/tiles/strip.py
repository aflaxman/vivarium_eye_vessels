"""What lies beside the larger vessels: the mean grey at 5, 10, ... 70 um outside a wall (half height) of vessels at least 25 um wide, as a share of the
mean grey of the net; and along the wall at 15 and 25 um outside it the spread of the grey (sd over mean) and how much of the wall is touched (grey above
half height at 12 um outside).   python strip.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from by_rim import centre
from curl import ordered
from uneven import at_the_tissue, grey, reference
Z = 3; UM = 10 / Z
OUT = np.arange(5.0, 71.0, 5.0)


def strip(path, least=150.0):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.zoom(nd.binary_dilation(centre(p), iterations=2).astype(float), Z, order=0) > 0.5
    q = nd.zoom(p, Z, order=3); soft = nd.gaussian_filter(q, 1.0 * Z)
    wide = nd.binary_opening(soft > 140, structure=np.ones((3, 3)), iterations=int(0.75 * Z))
    line = skeletonize(nd.binary_closing(wide, iterations=2)); line &= ~out
    n = nd.convolve(line.astype(int), np.ones((3, 3), int)) - 1
    lab, _ = nd.label(line & ~nd.binary_dilation(line & (n >= 3), iterations=4), np.ones((3, 3)))
    rows = []
    for i, box in enumerate(nd.find_objects(lab), 1):
        pix = np.argwhere(lab[box] == i)
        if len(pix) * UM < least:
            continue
        c = ordered(pix)
        if c is None:
            continue
        c = nd.gaussian_filter1d((c + (box[0].start, box[1].start)).astype(float), 60 / 2.355 / UM, axis=0, mode="nearest")
        at = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))] * UM; g = np.arange(0, at[-1], 5.0)
        if len(g) < 12:
            continue
        f = np.stack([np.interp(g, at, c[:, a]) for a in (0, 1)], 1); t = np.gradient(f, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9
        m = np.stack([-t[:, 1], t[:, 0]], 1); r = np.arange(-110, 110.1, 1.0) / UM
        prof = nd.map_coordinates(q, [(f[:, :1] + r * m[:, :1]), (f[:, 1:] + r * m[:, 1:])], order=1, mode="nearest"); mid = len(r) // 2
        halves = []
        for v in prof:
            lo = mid + np.argmax(v[mid - 8 : mid + 9]) - 8; a = b = lo
            while a > 0 and v[a] > 128: a -= 1
            while b < len(v) - 1 and v[b] > 128: b += 1
            halves.append((a, b))
        w = np.array([b - a for a, b in halves]); med = np.median(w)
        if med < 25 or med > 75:
            continue
        # the wall is the middle course of the wall, not where a capillary swells it
        lw = nd.gaussian_filter1d(nd.median_filter(np.array([a for a, _ in halves], float), 15), 3); rw = nd.gaussian_filter1d(nd.median_filter(np.array([b for _, b in halves], float), 15), 3)
        for j, v in enumerate(prof):
            for start, sign in ((lw[j], -1), (rw[j], 1)):
                k = start + sign * OUT
                rows.append(np.interp(k, np.arange(len(v)), v, left=np.nan, right=np.nan))
    net = nd.zoom(p, Z, order=3)[~out & ~nd.binary_dilation(wide, iterations=int(40 / UM))].mean()
    a = np.array(rows)
    return np.nanmean(a, 0) / net, net, [np.nanstd(a[:, k]) / np.nanmean(a[:, k]) for k in (2, 4)], np.nanmean(a[:, 1:3].mean(1) > 128), len(rows) * 5 / 2000


if __name__ == "__main__":
    print(" " * 11 + " ".join(f"{int(o):4d}" for o in OUT) + " um outside the wall | spread at 15, 25 | touched | mm of vessel")
    keep = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v, net, sp, touch, mm = strip(path); keep.setdefault("sim" if n[0] == "e" else "real", []).append([*v, *sp, touch, mm])
        print(f"{n:10s} " + " ".join(f"{x:4.2f}" for x in v) + f" | {sp[0]:.2f} {sp[1]:.2f} | {touch:.3f} | {mm:.1f}")
    for k, v in keep.items():
        v = np.mean(v, 0); print(f"{k:10s} " + " ".join(f"{x:4.2f}" for x in v[:-4]) + f" | {v[-4]:.2f} {v[-3]:.2f} | {v[-2]:.3f} | {v[-1]:.1f}")
