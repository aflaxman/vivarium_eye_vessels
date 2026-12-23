"""How the larger vessels run: along the middle of vessels of 26 um and more, the change of direction
over 60, 120, 240 and 480 um (root mean square, degrees), the sway about the course smoothed over
300 um (um, root mean square), and how the bends are shared out (kurtosis of the change over 60 um).
    python wave_of_wide.py NAME=PICTURE ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize
from uneven import at_the_tissue, belt, grey, reference, PICTURES
from twigs import wide_mask, Z
from wriggle import paths


def run(raw, barred=None, low=26.0):
    m = at_the_tissue(raw, reference).astype(float)
    big = np.clip(ndimage.zoom(m, Z, order=3, grid_mode=True, mode="nearest"), 0, 255)
    w = wide_mask(big, low)
    if barred is not None:
        x0, y0, x1, y1 = barred; w[y0 * Z : y1 * Z, x0 * Z : x1 * Z] = False
    w = ndimage.gaussian_filter(w.astype(float), 3) > 0.5
    line = skeletonize(w)
    # spurs shorter than 60 um do not part a vessel
    turn = {a: [] for a in (60, 120, 240, 480)}
    sway, total = [], 0.0
    for q in paths(line):
        q = np.asarray(q, float)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))] * 10.0 / Z
        if s[-1] < 250:
            continue
        at = np.arange(0, s[-1], 5.0)
        c = np.column_stack([np.interp(at, s, q[:, k]) for k in (0, 1)]) * 10.0 / Z
        c = np.column_stack([ndimage.gaussian_filter1d(c[:, k], 3.0, mode="nearest") for k in (0, 1)])
        g = np.gradient(c, axis=0)
        a = np.unwrap(np.arctan2(g[:, 0], g[:, 1]))
        total += s[-1] / 1000
        for d in turn:
            k = int(d / 5)
            if len(a) > k + 4:
                turn[d].append(np.degrees(a[k:] - a[:-k]))
        soft = np.column_stack([ndimage.gaussian_filter1d(c[:, k], 30.0, mode="nearest") for k in (0, 1)])
        off = np.hypot(*(c - soft).T)[20:-20]
        sway.append(off)
    t = [np.concatenate(turn[d]) if turn[d] else np.array([np.nan]) for d in turn]
    sw = np.concatenate(sway) if sway else np.array([np.nan])
    z = t[0]
    return [*(float(np.sqrt(np.mean(v**2))) for v in t), float(np.sqrt(np.mean(sw**2))), float(np.mean(z**4) / np.mean(z**2) ** 2), total]


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    print(" " * 12 + "".join(f"{h:>9s}" for h in ("turn 60", "120", "240", "480", "sway um", "kurt", "mm")))
    for n, p, b in rows:
        print(f"{n:12s}" + "".join(f"{v:9.1f}" for v in run(p, b)))
