"""middle_profile.py OUT.json NAME=DEEP_PATTERN,SUPERFICIAL_PATTERN:KEYS ... : how the grain of the deep dark middle changes with the distance from its rim, picture by picture.

For every eye: the dark middle of the deep and of the superficial picture as shape.middle_of finds them; in the deep one, by bins of the distance d (um) inside its rim, the mean grey, the spread, the share of black (0) and the 90th and 99th hundredths, all over the median grey of the lines of the deep net far out; the same by the distance to the rim of the superficial middle (negative outside it); and the mean of the superficial picture there. KEYS: a comma list, or 'all' for the 73 open scans."""
import glob, json, os, sys, warnings; warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np, scipy.ndimage as nd
from multiprocessing import Pool
from PIL import Image
from shape import ridges, middle_of, lines_of, UP, UM
EDGES = [0, 40, 80, 120, 160, 200, 250, 300, 400, 600]
OWN = [-300, -200, -150, -100, -50, 0, 50, 100, 150, 200, 300, 500]


def middle(path):
    a = np.asarray(Image.open(path).convert("L"), float); f = nd.zoom(a, UP, order=3, mode="nearest"); k, t = ridges(nd.gaussian_filter(f, 0.6)); dark = middle_of(k)
    out = ~dark & (nd.distance_transform_edt(~dark) * UM > 450); edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; sk, q = lines_of(k, t, out & edge)
    return a, dark, np.median(nd.gaussian_filter(f, 0.6)[sk]) if sk.any() else np.nan


def one(job):
    name, key, deep, up = job; a, dark, line = middle(deep); b, dark_b, line_b = middle(up); size = a.shape[0]; pick = (np.arange(size) * UP + UP // 2).astype(int)
    inside = nd.distance_transform_edt(dark) * UM; d = inside[np.ix_(pick, pick)]; s = nd.distance_transform_edt(dark_b) * UM - nd.distance_transform_edt(~dark_b) * UM; s = s[np.ix_(pick, pick)]
    def row(m):
        if m.sum() < 60: return [np.nan] * 6
        v = a[m] / line; return [float(v.mean()), float(v.std()), float((a[m] < 0.5).mean()), float(np.percentile(v, 90)), float(np.percentile(v, 99)), float(b[m].mean() / line_b)]
    by = [row((d > lo) & (d <= hi)) for lo, hi in zip(EDGES, EDGES[1:])]; own = [row((d > 20) & (s > lo) & (s <= hi)) for lo, hi in zip(OWN, OWN[1:])]
    both = (d > 20); cross = [[row(both & (d > lo) & (d <= hi) & (s <= 0))[0], row(both & (d > lo) & (d <= hi) & (s > 0))[0]] for lo, hi in ((20, 80), (80, 140), (140, 220))]
    return dict(name=name, key=key, area=float(dark.sum() * UM**2 / 1e6), area_up=float(dark_b.sum() * UM**2 / 1e6), line=float(line), by=by, own=own, cross=cross)


if __name__ == "__main__":
    jobs = []
    for a in sys.argv[2:]:
        name, rest = a.split("=", 1); pats, keys = rest.rsplit(":", 1); deep, up = pats.split(",")
        keys = [os.path.basename(f)[:7] for f in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png"))] if keys == "all" else keys.split(",")
        jobs += [(name, k, deep.replace("*", k), up.replace("*", k)) for k in keys]
    with Pool(int(os.environ.get("JOBS", 3))) as p: R = p.map(one, jobs, chunksize=2)
    json.dump(R, open(sys.argv[1], "w")); names = list(dict.fromkeys(r["name"] for r in R)); W = ["mean", "spread", "black", "90th", "99th", "upper mean"]
    for title, what, edges in (("by the distance inside the rim of the deep middle, um", "by", EDGES), ("by the distance inside the rim of the superficial middle, um (negative: outside it)", "own", OWN)):
        print("\n" + title); print(" " * 22 + "".join(f"{lo:>6}-{hi:<5}" for lo, hi in zip(edges, edges[1:])))
        for i, w in enumerate(W):
            for n in names:
                v = np.array([[r[what][j][i] for j in range(len(edges) - 1)] for r in R if r["name"] == n], float); print(f"{w:11s}{n:10s} " + "".join(f"{x:12.3f}" for x in np.nanmedian(v, 0)))
    print("\nmean at the same distance inside the deep rim, outside | inside the superficial middle (20-80, 80-140, 140-220 um)")
    for n in names: v = np.array([r["cross"] for r in R if r["name"] == n], float); print(f"{n:10s}", "  ".join(f"{np.nanmedian(v[:, i, 0]):.3f} | {np.nanmedian(v[:, i, 1]):.3f} (n {np.isfinite(v[:, i, 0] * v[:, i, 1]).sum()}, dif {np.nanmedian(v[:, i, 0] - v[:, i, 1]):+.3f})" for i in range(3)))
    for n in names: q = [r for r in R if r["name"] == n]; print(n, "area deep %.3f, superficial %.3f mm2 (medians), n %d" % (np.median([r["area"] for r in q]), np.median([r["area_up"] for r in q]), len(q)))
