"""Sharp turns of larger vessels between their junctions: python hooks.py KIND=PIC ...  for two thresholds: turns of more than 45, 60, 80, 100 degrees between the 60 um before and the 60 um after a place, a mm; and at junctions the smallest angle between any two arms: share below 25, 40; the largest: share below 140 (three arms, none goes on straight)"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from larger import *
PAIRS = ((0.10, 0.16), (0.14, 0.2), (0.17, 0.27))


def paths(s):
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; joint = nd.binary_dilation(s & (nb >= 3), np.ones((3, 3))) & s; lab, n = nd.label(s & ~joint, np.ones((3, 3))); out = []
    for k, sl in enumerate(nd.find_objects(lab), 1):
        yy, xx = np.nonzero(lab[sl] == k)
        if len(yy) < 12: continue
        P = np.c_[yy + sl[0].start, xx + sl[1].start]; d = np.abs(P[:, None] - P[None]).max(2); deg = (d == 1).sum(1); st = np.flatnonzero(deg <= 1); cur = st[0] if len(st) else 0; seen = [cur]; left = set(range(len(P))) - {cur}
        while left:
            q = min(left, key=lambda i: (P[i] - P[seen[-1]]) @ (P[i] - P[seen[-1]]))
            if d[q, seen[-1]] > 2: break
            seen.append(q); left.discard(q)
        out.append(P[seen].astype(float))
    return out, joint


def of_picture(raw):
    p = at_the_tissue(raw, REF).astype(float) / 255.0; big, r, way = response(p); out = []
    for lo, hi in PAIRS:
        s = pruned(skeletonize(apply_hysteresis_threshold(r, lo, hi)), 100.0); ps, joint = paths(s); long = 0.0; turns = []
        for P in ps:
            P = np.c_[nd.gaussian_filter1d(P[:, 0], 2, mode="nearest"), nd.gaussian_filter1d(P[:, 1], 2, mode="nearest")]; step = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] * UM; long += step[-1] / 1000
            if step[-1] < 130: continue
            at = np.arange(60, step[-1] - 60, 5.0); f = lambda q: np.c_[np.interp(q, step, P[:, 0]), np.interp(q, step, P[:, 1])]; a, b, c = f(at - 60), f(at), f(at + 60); u, v = b - a, c - b; t = np.degrees(np.abs((np.arctan2(v[:, 0], v[:, 1]) - np.arctan2(u[:, 0], u[:, 1]) + np.pi) % (2 * np.pi) - np.pi)); peak = [i for i in range(len(t)) if t[i] == t[max(0, i - 12) : i + 13].max()]; turns += [t[i] for i in peak]
        turns = np.array(turns); lab, n = nd.label(joint, np.ones((3, 3))); lows, highs = [], []; ends = [(P[0], P[min(11, len(P) - 1)]) for P in ps] + [(P[-1], P[max(-12, -len(P))]) for P in ps]; E = np.array([e[0] for e in ends]); F = np.array([e[1] for e in ends])
        for y, x in nd.center_of_mass(joint, lab, range(1, n + 1)):
            k = np.flatnonzero(np.hypot(E[:, 0] - y, E[:, 1] - x) < 5)
            if len(k) != 3: continue
            a = np.sort(np.arctan2(F[k, 0] - y, F[k, 1] - x)); g = np.degrees(np.r_[np.diff(a), 2 * np.pi - (a[-1] - a[0])]); pair = np.minimum(g, 360 - g); lows.append(pair.min()); highs.append(pair.max())
        lows, highs = np.array(lows), np.array(highs); out += [float((turns > q).sum() / long) for q in (45, 60, 80, 100)] + [float((lows < 25).mean()), float((lows < 40).mean()), float((highs < 140).mean()), long / 9]
    return out


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]:
        n, f = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(of_picture(G(f)))
    print("each: turns a mm of 45 60 80 100 degrees | arms < 25, < 40, none straight | mm a mm2, at", PAIRS)
    for k, v in kinds.items():
        v = np.array(v); q = v.mean(0); print(f"{k:5s}" + " || ".join(" ".join(f"{w:5.3f}" for w in q[8 * i : 8 * i + 4]) + " | " + " ".join(f"{w:4.2f}" for w in q[8 * i + 4 : 8 * i + 8]) for i in range(3)))
        if k == "pr": q = v.std(0, ddof=1); print("  sd " + " || ".join(" ".join(f"{w:5.3f}" for w in q[8 * i : 8 * i + 4]) + " | " + " ".join(f"{w:4.2f}" for w in q[8 * i + 4 : 8 * i + 8]) for i in range(3)))
