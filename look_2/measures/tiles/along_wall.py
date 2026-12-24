"""Threads that cross the strip beside the larger vessels, per mm of wall, at 15, 20, 25, 35, 50 um outside it: peaks along the wall by their
height over the mean of the net (above 0.8, 1.2, 1.6), and the width of a dark stretch between two peaks above 0.8.   What lies beside the larger vessels: the mean grey at 5, 10, ... 70 um outside a wall (half height) of vessels at least 25 um wide, as a share of the
mean grey of the net; and along the wall at 15 and 25 um outside it the spread of the grey (sd over mean) and how much of the wall is touched (grey above
half height at 12 um outside).   python strip.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from scipy.signal import find_peaks
from skimage.morphology import skeletonize
from by_rim import centre
from curl import ordered
from uneven import at_the_tissue, grey, reference
Z = 3; UM = 10 / Z
OUT = np.arange(5.0, 71.0, 5.0)
AT = (15.0, 20.0, 25.0, 35.0, 50.0)


def strip(path, least=150.0):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.zoom(nd.binary_dilation(centre(p), iterations=2).astype(float), Z, order=0) > 0.5
    q = nd.zoom(p, Z, order=3); soft = nd.gaussian_filter(q, 1.0 * Z)
    wide = nd.binary_opening(soft > 140, structure=np.ones((3, 3)), iterations=int(0.75 * Z))
    line = skeletonize(nd.binary_closing(wide, iterations=2)); line &= ~out
    n = nd.convolve(line.astype(int), np.ones((3, 3), int)) - 1
    lab, _ = nd.label(line & ~nd.binary_dilation(line & (n >= 3), iterations=4), np.ones((3, 3)))
    walls = []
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
        for start, sign in ((lw, -1), (rw, 1)):
            walls.append(np.stack([nd.map_coordinates(prof, [np.arange(len(prof)), start + sign * o], order=1, mode="nearest") for o in AT], 1))
    net = nd.zoom(p, Z, order=3)[~out & ~nd.binary_dilation(wide, iterations=int(40 / UM))].mean()
    mm = sum(len(w) for w in walls) * 0.005; out = []
    for k in range(len(AT)):
        share, long = [], []
        for w in walls:
            on = nd.gaussian_filter1d(w[:, k] / net, 0.8) > 0.9; share.append(on)
            lab, n = nd.label(on); long += [5.0 * (lab == q).sum() for q in range(1, n + 1)]
        share = np.concatenate(share); long = np.array(long)
        out.append([share.mean(), long.mean(), (long[long > 60]).sum() / (1000 * mm), (long > 60).sum() / mm])
    return np.array(out), mm


if __name__ == "__main__":
    print(" " * 11 + " ".join(f"| {int(o)} um: covered, mean um, share in stretches > 60 um, those a mm" for o in AT[:3]) + " | mm of wall")
    keep = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v, mm = strip(path); keep.setdefault("sim" if n[0] == "e" else "real", []).append(v)
        print(f"{n:10s} " + " ".join(f"|       {r[0]:4.2f} {r[1]:4.0f} {r[2]:5.3f} {r[3]:4.2f}" for r in v) + f" | {mm:.1f}")
    for k, v in keep.items():
        print(f"{k:10s} " + " ".join(f"|       {r[0]:4.2f} {r[1]:4.0f} {r[2]:5.3f} {r[3]:4.2f}" for r in np.mean(v, 0)))
