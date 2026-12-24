"""Two more groups of numbers of a deep picture: what lies under bright places of the upper picture, and how the net changes with the distance to the centre."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
from haze_get import get, C
from grain_mid import middle
yy, xx = np.mgrid[:300, :300]; CORNER = (yy < 45) & (xx < 45); OK = (np.hypot(yy - 150, xx - 150) > 75) & ~CORNER
E = (-.01, .05, .15, .3, .45, .6, .8, 1.01); Q = (60, 80, 90, 97); B = ((650, 850), (850, 1050), (1050, 1300), (1300, 1600), (1600, 2100))
PAIRS = {"sacconi": ("/look10_reader_kit/real/real_1.png", "/controls_deep/sacconi.png"), "singer": ("/look10_reader_kit/real/real_2.png", "/controls_deep/singer.png"), "terheyden": ("/controls_19/terheyden.png", "/controls_deep/terheyden.png"), "zheng": ("/controls_19/zheng.png", "/controls_deep/zheng.png")}


def under(u, d):
    u, d = u / np.percentile(u[OK], 99.5), d / d[OK].mean(); o = []
    for q in Q: o += [np.percentile(d[OK & (u > a) & (u <= b)], q) for a, b in zip(E[:-1], E[1:])]
    return o


def by_r(d):
    s = nd.gaussian_filter(d, 4.0); c = s[90:210, 90:210]; m = s < np.percentile(c, 12); lab, n = nd.label(m); k = np.bincount(lab[90:210, 90:210].ravel()); k[0] = 0; cy, cx = nd.center_of_mass(lab == k.argmax()); r = 10 * np.hypot(yy - cy, xx - cx); a = ~CORNER & (r > 600)
    fine, mid = (d - nd.gaussian_filter(d, 1.2)) ** 2, (nd.gaussian_filter(d, 1.2) - nd.gaussian_filter(d, 3.0)) ** 2; one, two, three = [], [], []
    for lo, hi in B:
        k = ~CORNER & (r >= lo) & (r < hi); one.append(d[k].mean() / d[a].mean()); two.append(np.percentile(d[k], 97) / np.percentile(d[a], 97)); three.append(np.sqrt(fine[k].mean() / mid[k].mean()))
    return one + two + three


def rim_run(d):
    """Along or across the rim by the distance from it (cosine of twice the angle), the rim over the circle of its area, and the radius of that circle, um."""
    d = d / 255.0; m, um = middle(d); H = [nd.gaussian_filter(d, 1.3, order=o) for o in ((2, 0), (1, 1), (0, 2))]; w = np.maximum(-(H[0] + H[2] - np.sqrt((H[0] - H[2]) ** 2 + 4 * H[1] ** 2)) / 2, 0); th = 0.5 * np.arctan2(2 * H[1], H[2] - H[0]) + np.pi / 2
    dist = nd.distance_transform_edt(~m) * um; gy, gx = np.gradient(nd.gaussian_filter(dist, 4.0)); rad = np.arctan2(gy, gx); least = np.percentile(w[~CORNER], 70); r = []
    for a, b in ((0, 50), (50, 100), (100, 170), (170, 260), (260, 400), (400, 700)):
        k = ~CORNER & (dist > a) & (dist <= b) & (w > least); r.append(float((w[k] * np.cos(2 * (th[k] - rad[k]))).sum() / w[k].sum()))
    area = m.sum() * um * um; e = np.gradient(nd.gaussian_filter(m.astype(float), 1.5)); return r + [float(np.hypot(*e).sum() * um / (2 * np.sqrt(np.pi * area))), float(np.sqrt(area / np.pi))]


def threads_of(deep):
    """How far a thread keeps its brightness and can be followed, its neighbours, long lines, and holes that close: the counts that parted the upper layers."""
    import warnings; warnings.filterwarnings("ignore")
    from outline import G
    import threads5, neighbours2, long_lines, betti
    raw = G(deep); t = threads5.threads(raw); nb = np.array(neighbours2.fine(raw)).reshape(-1, 3); l = long_lines.of_picture(raw); b = betti.of_picture(raw)
    return {"along": [float(v) for v in t[:6]] + [t[9], t[10]], "parallel": [float(v) for v in nb[4:9, 1]] + [float(v) for v in nb[4:9, 2]], "long": [float(v) for v in l], "pieces": [float(np.log(v + 0.5)) for v in b[2:18]], "closed": [float(np.log(v + 0.5)) for v in b[23:30]]}


def more(up, deep):
    u, d = get(up), get(deep); return {"under": [float(v) for v in under(u, d)], "by r": [float(v) for v in by_r(d)], "rim run": rim_run(d), **threads_of(deep)}


def targets():
    keep = Path("/dev/shm/look2/deep_more_targets.json")
    if not keep.exists():
        R = {n: more(C + u, C + d) for n, (u, d) in PAIRS.items()}; a = np.array([R[n]["under"] for n in ("sacconi", "singer", "terheyden")]); b = np.array([r["by r"] for r in R.values()]); c = np.array([r["rim run"] for r in R.values()])
        keep.write_text(json.dumps({"under": [a.mean(0).tolist(), np.maximum(a.std(0, ddof=1), 0.10).tolist()], "by r": [b.mean(0).tolist(), np.maximum(b.std(0, ddof=1), 0.03).tolist()], "rim run": [c.mean(0).tolist(), np.maximum(c.std(0, ddof=1), [0.05] * 6 + [0.04, 25.0]).tolist()], **{g: [np.mean([r[g] for r in R.values()], 0).tolist(), np.maximum(np.std([r[g] for r in R.values()], axis=0, ddof=1), f).tolist()] for g, f in (("along", [0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.3, 0.35]), ("parallel", [0.08] * 5 + [0.03] * 5), ("long", 0.006), ("pieces", 0.10), ("closed", 0.10))}}))
    return {g: [np.array(q) for q in v] for g, v in json.loads(keep.read_text()).items()}


if __name__ == "__main__":
    T = targets(); [print(g, np.round(m, 2).tolist(), "\n   sd", np.round(s, 2).tolist()) for g, (m, s) in T.items()]
