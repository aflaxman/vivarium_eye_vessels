"""twigs.py OUT.json NAME=PATTERN ... : what readers name in the drawn lines of deep pictures (the lines of shape.py at 15 mm a mm2, the outer field alone): short side twigs, short ties between
two forks, loose pieces, the angle at which a side line joins, kinks, and how often a line has another beside it that runs the same way."""
import glob, json, os, sys, numpy as np
sys.path.insert(0, "SCRATCH/tools_real")
import shape as Z
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd


def one(job):
    name, f = job; a = np.asarray(Image.open(f).convert("L"), float); a[:2] = a[2]; a[-2:] = a[-3]; a[:, :2] = a[:, 2:3]; a[:, -2:] = a[:, -3:-2]; b = nd.zoom(a, 2, order=3, mode="nearest"); Z.LENGTH = 15.0
    k, t = Z.ridges(nd.gaussian_filter(b, 0.6)); dark = Z.middle_of(k); away = nd.distance_transform_edt(~dark) * 5.0; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & (away > 450) & edge
    sk, q = Z.lines_of(k, t, out); th = Z.direction(sk); o = {}; mm = Z.length(sk & out) / 1000
    lab, n, ends, knot, nk = Z.segments(sk); idx = np.arange(1, n + 1); size = nd.sum(sk, lab, idx) * 5.0 * 1.12; place = np.array(nd.center_of_mass(sk, lab, idx)).reshape(-1, 2).astype(int); far = out[place[:, 0], place[:, 1]]
    # what every piece ends on: how many forks touch it, how many open ends it has
    big = nd.grey_dilation(lab, footprint=np.ones((3, 3))); touch = np.zeros(n + 1, int); kr, kc = np.nonzero(knot); pairs = set()
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            r, c = kr + dr, kc + dc; ok = (r >= 0) & (r < sk.shape[0]) & (c >= 0) & (c < sk.shape[1]); l = lab[r[ok], c[ok]]; g = knot[kr[ok], kc[ok]]; m = l > 0; pairs.update(zip(l[m].tolist(), g[m].tolist()))
    for l, g in pairs: touch[l] += 1
    touch = touch[1:]; total = size[far].sum()
    twig, tie, loose = (touch == 1), (touch >= 2), (touch == 0)
    for w, m in (("twig", twig), ("tie", tie), ("loose", loose)):
        L = size[far & m]; o[f"{w}_share"] = L.sum() / total; o[f"{w}_mean"] = L.mean() if len(L) else np.nan
        for lo, hi in ((0, 35), (35, 70), (70, 110), (110, 1e9)): o[f"{w}_{lo}"] = ((L >= lo) & (L < hi)).sum() / mm
    # the angle at which the third line of a fork joins the two that go on into each other
    ang, thru = [], []; R = 7; at = np.array(nd.center_of_mass(knot > 0, knot, np.arange(1, nk + 1))).reshape(-1, 2)
    for p in at:
        i, j = int(round(p[0])), int(round(p[1]))
        if not (R + 1 <= i < 599 - R and R + 1 <= j < 599 - R) or not out[i, j]: continue
        w = sk[i - R:i + R + 1, j - R:j + R + 1]; r, c = np.nonzero(w); d = np.hypot(r - R, c - R); ring = np.zeros_like(w); ring[r[(d > R - 1.6) & (d <= R + 0.2)], c[(d > R - 1.6) & (d <= R + 0.2)]] = True; l, m = nd.label(ring, np.ones((3, 3)))
        if m != 3: continue
        u = np.array([np.arctan2(*(np.array(nd.center_of_mass(l == x)) - R)) for x in (1, 2, 3)]); e = np.exp(1j * u); best = min(((0, 1, 2), (0, 2, 1), (1, 2, 0)), key=lambda x: (e[x[0]] * np.conj(e[x[1]])).real); s = e[best[0]] - e[best[1]]
        ang.append(np.degrees(np.arccos(np.clip(abs((np.conj(e[best[2]]) * s / abs(s)).real), 0, 1)))); thru.append(180 - np.degrees(np.arccos(np.clip((e[best[0]] * np.conj(e[best[1]])).real, -1, 1))))
    o["fork_angle"] = float(np.mean(ang)); o["fork_steep"] = float((np.array(ang) > 60).mean()); o["fork_bend"] = float(np.mean(thru))
    # kinks: the turn between the 25 um before and the 25 um after a place of a piece
    turns = []; sl = nd.find_objects(lab)
    for i in np.nonzero(far & (size > 65))[0]:
        s = sl[i]; m = lab[s] == i + 1; p = path(m)
        if len(p) < 13: continue
        p = nd.gaussian_filter1d(p.astype(float), 1.0, axis=0, mode="nearest"); u = p[5:-5] - p[:-10]; v = p[10:] - p[5:-5]; x = np.degrees(np.arccos(np.clip((u * v).sum(1) / np.maximum(np.hypot(*u.T) * np.hypot(*v.T), 1e-9), -1, 1))); peak = (x == nd.maximum_filter1d(x, 7)); turns.append((len(p) * 5.6 / 1000, (peak & (x > 35)).sum(), (peak & (x > 55)).sum(), x.mean()))
    T = np.array(turns); o["kinks_35"] = T[:, 1].sum() / T[:, 0].sum(); o["kinks_55"] = T[:, 2].sum() / T[:, 0].sum(); o["bend_25"] = np.average(T[:, 3], weights=T[:, 0])
    # another line beside a place of a line, 35 to 75 um away across its course, that runs the same way within 20 degrees
    r, c = np.nonzero(sk & out); g = th[r, c]; side = []
    for sign in (1, -1):
        has = np.zeros(len(r), bool)
        for d in np.arange(7, 15.5, 0.5):
            for off in (-1.0, 0.0, 1.0):
                i = np.round(r + sign * d * np.cos(g) + off * np.sin(g)).astype(int); j = np.round(c - sign * d * np.sin(g) + off * np.cos(g)).astype(int); ok = (i >= 0) & (i < 600) & (j >= 0) & (j < 600); i, j = np.clip(i, 0, 599), np.clip(j, 0, 599); has |= ok & sk[i, j] & (np.abs((th[i, j] - g + np.pi / 2) % np.pi - np.pi / 2) < np.radians(20))
        side.append(has)
    o["beside_one"] = float((side[0] | side[1]).mean()); o["beside_both"] = float((side[0] & side[1]).mean())
    return name, os.path.basename(f), {a: float(v) for a, v in o.items()}


def path(m):
    """The pixels of a piece without forks, from one end to the other."""
    r, c = np.nonzero(m); left = {(int(a), int(b)) for a, b in zip(r, c)}; near = lambda p: [(p[0] + i, p[1] + j) for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)) if (p[0] + i, p[1] + j) in left]
    start = min(left, key=lambda p: (len(near(p)), p)); way = [start]; left.discard(start)
    while True:
        x = near(way[-1])
        if not x: return np.array(way)
        way.append(x[0]); left.discard(x[0])


if __name__ == "__main__":
    jobs = [(a.split("=", 1)[0], f) for a in sys.argv[2:] for f in sorted(glob.glob(a.split("=", 1)[1]))]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: R = pool.map(one, jobs, chunksize=2)
    d = {}
    for n, k, o in R: d.setdefault(n, {})[k] = o
    json.dump(d, open(sys.argv[1], "w")); names = list(d); real = d.get("real"); print(f"{'':16s}" + "".join(f"{n[:9]:>10s}" for n in names) + "   share of pairs in which the drawn one is the higher")
    for m in R[0][2]:
        v = {n: np.array([x[m] for x in d[n].values()], float) for n in names}; u = {n: x[np.isfinite(x)] for n, x in v.items()}; line = f"{m:16s}" + "".join(f"{np.median(u[n]):10.3f}" for n in names)
        if real: line += "   " + " ".join(f"{np.mean([(x > u['real']).mean() + 0.5 * (x == u['real']).mean() for x in u[n]]):5.2f}" for n in names if n != "real")
        print(line)
