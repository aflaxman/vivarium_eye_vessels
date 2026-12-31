"""regions.py SAVED_PATTERN NAME=PATTERN ... : does the texture of the deep picture differ from place to place as much as in saved scans? Windows of WIN um (env, 480) at half steps, all farther
than .55 mm from the middle; in each about thirty numbers of its texture. Printed: the spread of every number between the windows of one scan (mean over the scans; in brackets the difference from the
saved scans in standard errors), and the spread of the scans' own means. /opt/vml -I."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage

WIN = int(os.environ.get("WIN", 480)) // 10
LEAVE = ("good062", "good074", "good077", "good053", "good068")
BANDS = [(28, 38), (38, 52), (52, 70), (70, 95), (95, 130), (130, 180), (180, 260)]


def band(p, lo, hi):  # wavelengths um, picture of 10 um a pixel
    s1, s2 = lo / 10 / (2 * np.pi) * 1.2, hi / 10 / (2 * np.pi) * 1.2
    return ndimage.gaussian_filter(p, s1, mode="reflect") - ndimage.gaussian_filter(p, s2, mode="reflect")


def numbers(path):
    p = np.asarray(Image.open(path).convert("L"), float) / 255.0
    maps = {"mean": p}
    bands = [band(p, *b) for b in BANDS]
    g = [ndimage.gaussian_filter(p, s, order=o, mode="reflect") for s in (1.0,) for o in ((0, 1), (1, 0))]
    jxx, jyy, jxy = g[0] ** 2, g[1] ** 2, g[0] * g[1]
    s = ndimage.gaussian_filter(p, 0.9, mode="reflect")
    hxx, hyy, hxy = (ndimage.gaussian_filter(p, 1.2, order=o, mode="reflect") for o in ((0, 2), (2, 0), (1, 1)))
    root = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2); ridge = np.maximum(-((hxx + hyy) / 2 - root), 0.0); valley = np.maximum((hxx + hyy) / 2 + root, 0.0)
    theta = 0.5 * np.arctan2(2 * hxy, hxx - hyy)
    n = p.shape[0]; rows = []
    for y in range(3, n - WIN - 2, WIN // 2):
        for x in range(3, n - WIN - 2, WIN // 2):
            cy, cx = y + WIN / 2 - n / 2, x + WIN / 2 - n / 2
            if np.hypot(cx, cy) < 55 + 0.35 * WIN: continue
            w = (slice(y, y + WIN), slice(x, x + WIN)); q = p[w]; sq = s[w]; r = {}
            m = q.mean(); sd = q.std(); r["mean"] = np.log(m); r["contrast"] = np.log(sd / m); r["skew"] = ((sq - sq.mean()) ** 3).mean() / sq.std() ** 3
            r["black"] = np.log((q < 0.04).mean() + 0.02); r["top 5%"] = np.log(np.percentile(sq, 95) / m); r["low 25%"] = np.percentile(sq, 25) / m
            e = np.array([(b[w] ** 2).mean() for b in bands]); tot = e.sum()
            for (lo, hi), v in zip(BANDS, e): r[f"energy {lo}-{hi}"] = np.log(v / tot)
            r["energy"] = np.log(tot / m ** 2)
            for i in (1, 3): r[f"skew of band {BANDS[i][0]}"] = (bands[i][w] ** 3).mean() / (bands[i][w] ** 2).mean() ** 1.5
            a, b_, c = jxx[w].mean(), jyy[w].mean(), jxy[w].mean(); r["one direction"] = np.sqrt((a - b_) ** 2 + 4 * c * c) / (a + b_)
            rw = ridge[w]; vw = valley[w]; r["ridges"] = np.log(rw.mean() / m); r["valleys"] = np.log(vw.mean() / m); r["ridge over valley"] = r["ridges"] - r["valleys"]
            t = theta[w]; big = rw > np.percentile(rw, 80); r["direction of ridges"] = abs(np.exp(2j * t[big]).mean())
            strong = sq > 1.35 * sq.mean(); lab, k = ndimage.label(strong, np.ones((3, 3))); sizes = np.bincount(lab.ravel())[1:]; r["bright pieces"] = np.log(k + 1.0); r["size of pieces"] = np.log((sizes ** 2).sum() / max(sizes.sum(), 1))
            dark = sq < 0.5 * sq.mean(); lab, k = ndimage.label(dark); sizes = np.bincount(lab.ravel())[1:]; r["dark pieces"] = np.log(k + 1.0); r["size of dark"] = np.log((sizes ** 2).sum() / max(sizes.sum(), 1) + 1)
            dist = ndimage.distance_transform_edt(~strong); r["far from bright"] = np.log(np.percentile(dist, 95) + 0.5)
            q1 = q - ndimage.uniform_filter(q, 3); r["finest"] = np.log((q1 ** 2).mean() / m ** 2)
            fx, fy = np.abs(np.diff(q, axis=1)).mean(), np.abs(np.diff(q, axis=0)).mean(); r["steps x over y"] = np.log(fx / fy)
            rows.append([(y, x)] + [r[k] for k in sorted(r)])
    names = sorted(r)
    return names, np.array([row[0] for row in rows]), np.array([row[1:] for row in rows], float)


def files(pattern): return [f for f in sorted(glob.glob(pattern)) if not any(k in f for k in LEAVE)]


def main():
    sets = {"saved": files(sys.argv[1])}
    for a in sys.argv[2:]: k, v = a.split("=", 1); sets[k] = files(v)
    out = {}
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        for k, f in sets.items(): out[k] = pool.map(numbers, f, chunksize=2)
    names = out["saved"][0][0]; within = {k: np.array([v[2].std(0) for v in o]) for k, o in out.items()}; means = {k: np.array([v[2].mean(0) for v in o]) for k, o in out.items()}
    if os.environ.get("OUT"): np.savez(os.environ["OUT"], names=names, **{f"{k}|{i}": v[2] for k, o in out.items() for i, v in enumerate(o)}, **{f"at|{k}": o[0][1] for k, o in out.items()})
    ks = list(sets); print(f"{'':22s}" + "".join(f"{k[:9]:>19s}" for k in ks)); print("spread between the windows of one scan (standard errors from saved)")
    def eyes(k, a):  # scans of one eye are one
        f = sets[k]
        if k == "saved": return a
        e = np.array([os.path.basename(x)[:6] for x in f]); return np.array([a[e == u].mean(0) for u in np.unique(e)])
    for j, nm in enumerate(names):
        s = within["saved"][:, j]; line = f"{nm:22s}{s.mean():10.3f}         "
        for k in ks[1:]: m = eyes(k, within[k])[:, j]; line += f"{m.mean():11.3f} ({(m.mean() - s.mean()) / np.hypot(s.std(ddof=1) / len(s) ** .5, m.std(ddof=1) / len(m) ** .5):+5.1f})"
        print(line)
    print("means of the scans: mean, spread (saved); difference in spreads of the saved, and the spread as a share of theirs")
    for j, nm in enumerate(names):
        s = means["saved"][:, j]; line = f"{nm:22s}{s.mean():9.3f} {s.std(ddof=1):6.3f}   "
        for k in ks[1:]: m = means[k][:, j]; line += f"{(m.mean() - s.mean()) / s.std(ddof=1):+11.2f} {m.std(ddof=1) / s.std(ddof=1):5.2f}  "
        print(line)


if __name__ == "__main__": main()
