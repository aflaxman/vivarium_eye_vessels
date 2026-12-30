"""scanlines.py REAL_PATTERN NAME=PATTERN[:KEYS] ... : what a picture (300 x 300 pixels of 10 um) shows of its scan lines. (1) how far each row lies beside the one before it, from the peak of their correlation outside the dark middle, against the same of the columns; (2) the ground of the dark middle, 60 um inside its outline: the spread of the means of rows over that of columns in the same square, neighbour correlations along and across, bright specks a mm2, the darkest row. Tenth, middle, ninetieth hundredth of the real ones; of every other family its middle and its distance in robust standard deviations of the real ones."""
import glob, json, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
UM, UP = shape.UM, shape.UP
MOST = 4


def beside(b, keep):
    """The shift of every row against the row before, in pixels, by the peak of the correlation."""
    f = b - nd.gaussian_filter1d(b, 8, axis=1); s = np.full(len(b) - 1, np.nan); top = np.full(len(b) - 1, np.nan)
    for i in range(len(b) - 1):
        u, v = f[i], f[i + 1]; ku, kv = keep[i], keep[i + 1]; c = []
        for d in range(-MOST, MOST + 1):
            j = np.arange(MOST, b.shape[1] - MOST); ok = ku[j] & kv[j + d]; x, y = u[j][ok], v[j + d][ok]
            c.append(np.nan if ok.sum() < 80 else (x * y).mean() / np.sqrt((x * x).mean() * (y * y).mean() + 1e-9))
        c = np.array(c)
        if np.isnan(c).any(): continue
        k = int(c.argmax()); top[i] = c[k]
        if 0 < k < len(c) - 1: s[i] = k - MOST + 0.5 * (c[k - 1] - c[k + 1]) / (c[k - 1] - 2 * c[k] + c[k + 1] - 1e-9)
        else: s[i] = k - MOST
    return s, top


def one(f):
    small = np.asarray(Image.open(f).convert("L"), float); a = nd.zoom(small, UP, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(a, 0.6)); dark = shape.middle_of(k)
    away = nd.distance_transform_edt(~dark) * UM; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; sk, _ = shape.lines_of(k, t, ~dark & (away > 450) & edge)
    M = np.median(nd.gaussian_filter(a, 0.8)[sk & (away > 100) & edge]); inn = (nd.distance_transform_edt(dark) * UM)[::UP, ::UP]; dk = dark[::UP, ::UP]; b = small; r = {}
    for name, p, q in (("rows", b, ~dk), ("cols", b.T, ~dk.T)):
        s, top = beside(p, q); s = s[np.isfinite(s)]; d = s - nd.uniform_filter1d(s, 9); r[f"{name}: spread of the shift, px"] = 1.4826 * np.median(np.abs(d - np.median(d))); r[f"{name}: 95 % of the shifts, px"] = np.percentile(np.abs(d), 95)
        r[f"{name}: share over 0.5 px"] = (np.abs(d) > 0.5).mean(); r[f"{name}: share over 1 px"] = (np.abs(d) > 1).mean(); r[f"{name}: likeness of neighbours"] = np.nanmedian(top); r[f"{name}: least likeness"] = np.nanpercentile(top, 2)
    r["rows/cols: spread"] = r["rows: spread of the shift, px"] / r["cols: spread of the shift, px"]; r["rows/cols: likeness"] = r["rows: likeness of neighbours"] / r["cols: likeness of neighbours"]
    z = inn > 60; ys, xs = np.nonzero(z)
    if len(ys) > 150:
        cy, cx = int(np.median(ys)), int(np.median(xs)); h = 4
        while z[max(cy - h - 1, 0):cy + h + 2, max(cx - h - 1, 0):cx + h + 2].all() and h < 60: h += 1
        q = b[cy - h:cy + h + 1, cx - h:cx + h + 1]; r["middle: half of the square, px"] = h
        r["middle: spread of row means / lines"] = q.mean(1).std() / M; r["middle: spread of col means / lines"] = q.mean(0).std() / M; r["middle: rows / cols"] = q.mean(1).std() / max(q.mean(0).std(), 1e-6)
        r["middle: darkest row / median row"] = q.mean(1).min() / max(np.median(q.mean(1)), 1e-6); r["middle: brightest row / median row"] = q.mean(1).max() / max(np.median(q.mean(1)), 1e-6)
        g = b - b[z].mean(); c = lambda u, v, m: (u[m] * v[m]).mean() / max((g[z] ** 2).mean(), 1e-6)
        for d in (1, 2, 4): r[f"middle: along {d}"] = c(g[:, :-d], g[:, d:], z[:, :-d] & z[:, d:]); r[f"middle: across {d}"] = c(g[:-d], g[d:], z[:-d] & z[d:])
        peak = (b == nd.maximum_filter(b, 3)) & z; mm2 = z.sum() * 1e-4; r["middle: grey / lines"] = b[z].mean() / M; r["middle: sd / lines"] = b[z].std() / M
        for w in (0.3, 0.45, 0.6, 0.8): r[f"middle: specks over {w} a mm2"] = (peak & (b > w * M)).sum() / mm2
        r["middle: 99th / 50th"] = np.percentile(b[z], 99) / max(np.percentile(b[z], 50), 1); r["middle: skew"] = ((b[z] - b[z].mean()) ** 3).mean() / b[z].std() ** 3
    return r


if __name__ == "__main__":
    fam = {"real": sorted(glob.glob(sys.argv[1]))}
    for arg in sys.argv[2:]:
        n, p = arg.split("=", 1); p, _, keys = p.partition(":"); fam[n] = [p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p))
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: got = {n: pool.map(one, fs) for n, fs in fam.items()}
    if os.environ.get("OUT"): json.dump({n: dict(zip([os.path.basename(f) for f in fam[n]], got[n])) for n in fam}, open(os.environ["OUT"], "w"))
    keys = [k for k in max(got["real"], key=len)]; print(f"{'':38s}{'real ' + str(len(got['real'])):>26s}  " + "".join(f"{n + ' ' + str(len(v)):>18s}" for n, v in got.items() if n != "real"))
    for key in keys:
        v = np.array([q.get(key, np.nan) for q in got["real"]]); v = v[np.isfinite(v)]; m = np.median(v); s = max((np.percentile(v, 75) - np.percentile(v, 25)) / 1.349, 1e-9); line = f"{key:38s}{np.percentile(v, 10):8.3f}{m:9.3f}{np.percentile(v, 90):9.3f}  "
        for n, w in got.items():
            if n != "real": x = np.nanmedian([q.get(key, np.nan) for q in w]); line += f"{x:10.3f}{(x - m) / s:+7.1f}{'*' if abs((x - m) / s) > 2 else ' '}"
        print(line)
