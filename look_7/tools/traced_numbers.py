"""traced_numbers.py NAME=PATTERN ... : numbers of traced networks (retrace.py: tr_*.pkl), outside 0.8 mm: joints (ends of paths that meet within 8 um), free ends, length of paths between them, how straight a path is,
how the lumen goes along a path (correlation by distance) and with the distance from a joint."""
import glob, pickle, sys
import numpy as np
from scipy.spatial import cKDTree
S = "SCRATCH"; sys.path.insert(0, S + "/wt/src")


def paths(p):
    N, s, meta, *_ = pickle.load(open(p, "rb")); x, y = N["x"].to_numpy() - meta["field"]["centre"][0], N["y"].to_numpy() - meta["field"]["centre"][1]; m = (s["bed"].to_numpy() == 3) & (s["role"].to_numpy() == 7); a, b, r = s["a"].to_numpy()[m], s["b"].to_numpy()[m], s["radius"].to_numpy()[m]
    new = np.r_[True, a[1:] != b[:-1]]; first = np.flatnonzero(new); last = np.r_[first[1:], len(a)]; return [(x[np.r_[a[i:j], b[j - 1]]], y[np.r_[a[i:j], b[j - 1]]], 2000 * r[i:j]) for i, j in zip(first, last)]


def main():
    for arg in sys.argv[1:]:
        name, _, pat = arg.partition("="); rows, acf, near = [], [], []
        for p in sorted(glob.glob(pat)):
            P = [q for q in paths(p) if np.hypot(q[0].mean(), q[1].mean()) > 0.8 and abs(q[0]).max() < 1.4 and abs(q[1]).max() < 1.4]; area = 2.8 ** 2 - np.pi * .64; E = np.array([(q[0][k], q[1][k]) for q in P for k in (0, -1)]); t = cKDTree(E)
            n = np.array([len(t.query_ball_point(e, .008)) for e in E]); L = np.array([np.hypot(np.diff(q[0]), np.diff(q[1])).sum() for q in P]); C = np.array([np.hypot(q[0][-1] - q[0][0], q[1][-1] - q[1][0]) for q in P]); free = n == 1
            rows.append([L.sum() / area, (1 / n[n >= 3]).sum() / area, free.sum() / area, 1000 * np.average(L, weights=None), 1000 * np.average(L, weights=L), (C[L > .05] / L[L > .05]).mean(), np.average((L > .15), weights=L)])
            al = np.log(np.concatenate([q[2] for q in P])); mu, var = al.mean(), al.var(); num, den = np.zeros(9), np.zeros(9)
            for q in P:
                d = np.r_[0, np.cumsum(np.hypot(np.diff(q[0]), np.diff(q[1])))]; mid = (d[1:] + d[:-1]) / 2; v = np.log(q[2]) - mu; D = abs(mid[:, None] - mid[None]); V = v[:, None] * v[None]; k = np.floor(D / .02).astype(int); g = (k < 9) & (D > 0); np.add.at(num, k[g], V[g]); np.add.at(den, k[g], 1)
            acf.append(num / den / var); far = [[] for _ in range(6)]
            for i, q in enumerate(P):
                d = np.r_[0, np.cumsum(np.hypot(np.diff(q[0]), np.diff(q[1])))]; mid = (d[1:] + d[:-1]) / 2; v = np.log(q[2]) - mu
                for k, dist in ((0, mid), (1, d[-1] - mid)):
                    if n[2 * i + k] >= 3:
                        for u, w in zip(dist, v):
                            if u < .06: far[int(u / .01)].append(w)
            near.append([np.mean(f) for f in far])
        m = np.mean(rows, 0); print(f"{name}: length {m[0]:.1f} mm/mm2, joints {m[1]:.0f}/mm2, free ends {m[2]:.0f}/mm2, path {m[3]:.0f} um (by length {m[4]:.0f}), chord/arc {m[5]:.3f}, share of length in paths over 150 um {m[6]:.2f}"); print("   correlation of log lumen along a path by 20 um:", np.round(np.mean(acf, 0), 2)); print("   log lumen from a joint by 10 um:", np.round(np.mean(near, 0), 3))


if __name__ == "__main__": main()
