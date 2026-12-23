"""Where the greys lie: in windows of 60, 100, 200 and 400 um of the net (away from wide vessels and the
dark centre, greys matched on the tissue) the local 15 % (the floor of the gaps), median and 90 %
quantile (the brightest threads): their mean over the picture and how much they vary from place to
place; and of the crests of threads the brightness: mean, spread, and the spread of its mean over 100 um.
    python tones.py NAME=PICTURE ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES
from beside import directions


def tones(raw, barred=None):
    p = at_the_tissue(raw, reference).astype(float)
    d = ndimage.distance_transform_edt(~belt.zone_of(raw))
    wide = ndimage.binary_opening(ndimage.gaussian_filter(p / 255.0, 2.0) > 0.52, iterations=1)
    ok = (d > 25) & ~ndimage.binary_dilation(wide, iterations=3)
    ok[:4] = ok[-4:] = False; ok[:, :4] = ok[:, -4:] = False
    if barred is not None:
        x0, y0, x1, y1 = barred; ok[y0:y1, x0:x1] = False
    q = np.where(ok, p, np.nan)
    out = []
    for w in (6, 10, 20, 40):
        v = []
        for i in range(0, p.shape[0] - w + 1, max(2, w // 2)):
            for j in range(0, p.shape[0] - w + 1, max(2, w // 2)):
                a = q[i : i + w, j : j + w]
                a = a[np.isfinite(a)]
                if len(a) >= 0.7 * w * w:
                    v.append((*np.quantile(a, (0.15, 0.5, 0.9)), a.mean()))
        v = np.array(v)
        out.append([v[:, 0].mean(), v[:, 1].mean(), v[:, 2].mean(), v[:, 0].std(), v[:, 1].std(), v[:, 2].std(), v[:, 3].std()])
    # crests: local maxima across the thread
    a, c, _ = directions(raw, barred)
    nx, ny = -np.sin(a), np.cos(a)
    yy, xx = np.mgrid[: p.shape[0], : p.shape[1]].astype(float)
    s = ndimage.gaussian_filter(p, 0.5)
    one = ndimage.map_coordinates(s, [yy + ny, xx + nx], order=1, mode="nearest"); two = ndimage.map_coordinates(s, [yy - ny, xx - nx], order=1, mode="nearest")
    crest = (s >= one) & (s >= two) & ok & (c > 0)
    b = p[crest]
    m = ndimage.gaussian_filter(np.where(crest, p, 0.0), 5.0) / np.maximum(ndimage.gaussian_filter(crest.astype(float), 5.0), 1e-6)
    # valleys: local minima across
    low = (s <= one) & (s <= two) & ok
    g = p[low]
    return out, [b.mean(), b.std(), *np.quantile(b, (0.1, 0.25, 0.5, 0.75, 0.9)), m[crest].std(), g.mean(), g.std(), *np.quantile(g, (0.25, 0.5, 0.75, 0.9))]


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    res = {n: tones(p, b) for n, p, b in rows}
    for k, w in enumerate((60, 100, 200, 400)):
        print(f"windows of {w} um: floor, median, top; their spread from place to place; spread of the mean")
        for n in res:
            print(f"  {n:12s}" + "".join(f"{v:8.1f}" for v in res[n][0][k]))
    print("crests: mean, spread, quantiles 10 25 50 75 90, spread of the mean over 100 um | valleys: mean, spread, quantiles 25 50 75 90")
    for n in res:
        print(f"  {n:12s}" + "".join(f"{v:7.1f}" for v in res[n][1]))
