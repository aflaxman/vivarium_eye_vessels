"""whole_lines.py : traced networks as whole lines. paths_of(net): the paths between ends and joints; whole(paths): at every joint (ends within 8 um) the two arms that go straightest into each other (within 60 degrees of straight)
belong to one line. As a program: whole_lines.py NAME=PATTERN ... prints how brightness (the normal score z of log lumen) goes with lines: share of the variance between lines, z by the length of a line, by its place at a joint."""
import glob, pickle, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.special import ndtri
S = "SCRATCH"; sys.path.insert(0, S + "/wt/src")


def paths_of(net):
    N, s, meta, *_ = net; c = meta["field"]["centre"]; x, y = (N.x.to_numpy(float) - c[0]) * 1000, (N.y.to_numpy(float) - c[1]) * 1000; rows = np.flatnonzero((s.bed.to_numpy() == 3) & (s.role.to_numpy() == 7)); a, b = s.a.to_numpy()[rows], s.b.to_numpy()[rows]
    new = np.r_[True, a[1:] != b[:-1]]; first = np.flatnonzero(new); last = np.r_[first[1:], len(a)]; lum = 2000 * s.radius.to_numpy(float)[rows]; l = np.log(lum); z = ndtri((np.argsort(np.argsort(l)) + 0.5) / len(l)); out = []
    for i, j in zip(first, last): n = np.r_[a[i:j], b[j - 1]]; out.append({"nodes": n, "x": x[n], "y": y[n], "rows": rows[i:j], "z": z[i:j], "step": np.hypot(np.diff(x[n]), np.diff(y[n]))})
    return out


def whole(P, near=8.0, reach=25.0, bend=60.0):
    """-> label of the line of every path, the joints as lists of (path, end), the pair that goes on at every joint."""
    E = np.array([(p["x"][k], p["y"][k]) for p in P for k in (0, -1)]); t = cKDTree(E); up = list(range(len(E)))
    def top(i, up):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for i, j in t.query_pairs(near): up[top(i, up)] = top(j, up)
    groups = {}
    for i in range(len(E)): groups.setdefault(top(i, up), []).append(i)
    D = np.zeros((len(E), 2))
    for i in range(len(E)):
        p = P[i // 2]; xs, ys, st = (p["x"], p["y"], p["step"]) if i % 2 == 0 else (p["x"][::-1], p["y"][::-1], p["step"][::-1]); j = min(int(np.searchsorted(np.cumsum(st), reach)) + 1, len(xs) - 1); d = np.array([xs[j] - xs[0], ys[j] - ys[0]]); D[i] = d / max(np.hypot(*d), 1e-9)
    line = list(range(len(P))); joints = []
    for g in groups.values():
        if len(g) < 2: continue
        g = list(g); pairs = []; free = set(g)
        order = sorted((float(D[i] @ D[j]), i, j) for k, i in enumerate(g) for j in g[:k] if i // 2 != j // 2)
        for q, i, j in order:
            if q < -np.cos(np.radians(bend)) and i in free and j in free: pairs.append((i, j)); free -= {i, j}; line[top(i // 2, line)] = top(j // 2, line)
        joints.append((g, pairs))
    lab = np.array([top(i, line) for i in range(len(P))]); return np.unique(lab, return_inverse=True)[1], joints, D


def main():
    for arg in sys.argv[1:]:
        name, _, pat = arg.partition("="); R, Z, LEN, tops, by, arms3 = [], [], [], [], [], []
        for f in sorted(glob.glob(pat)):
            P = paths_of(pickle.load(open(f, "rb"))); lab, joints, D = whole(P); L = np.array([p["step"].sum() for p in P]); zp = np.array([np.average(p["z"], weights=p["step"] + 1e-6) for p in P]); n = lab.max() + 1; ll = np.bincount(lab, L, n); lz = np.bincount(lab, L * zp, n) / np.maximum(ll, 1e-9); allz = np.concatenate([p["z"] for p in P]); w = np.concatenate([p["step"] for p in P])
            tot = np.average((allz - np.average(allz, weights=w)) ** 2, weights=w); between = np.average((lz - np.average(lz, weights=ll)) ** 2, weights=ll); pathb = np.average((zp - np.average(zp, weights=L)) ** 2, weights=L); q = np.percentile(ll, (0, 100)); R.append([between / tot, pathb / tot, np.average(ll, weights=ll), np.average(ll > 300, weights=ll), n / 9.0]); Z += list(lz); LEN += list(ll)
            for g, pairs in joints:
                if len(g) != 3: continue
                e = {}
                for i in g: p = P[i // 2]; zz, st = (p["z"], p["step"]) if i % 2 == 0 else (p["z"][::-1], p["step"][::-1]); k = max(int(np.searchsorted(np.cumsum(st), 40.0)), 1); e[i] = float(np.average(zz[:k], weights=st[:k] + 1e-6))
                s = sorted(g, key=lambda i: -e[i]); ang = [(float(D[i] @ D[j]), {i, j}) for k, i in enumerate(g) for j in g[:k]]; tops.append(min(ang, key=lambda v: v[0])[1] == {s[0], s[1]}); arms3.append([e[i] for i in s])
                if pairs: m = pairs[0]; third = [i for i in g if i not in m][0]; by.append([(e[m[0]] + e[m[1]]) / 2, abs(e[m[0]] - e[m[1]]), e[third]])
        Z, LEN, by, arms3 = np.array(Z), np.array(LEN), np.array(by), np.array(arms3); r = np.mean(R, 0); print(f"{name}: share of the variance of z between whole lines {r[0]:.2f}, between paths {r[1]:.2f}; length of a line by length {r[2]:.0f} um, share in lines over 300 um {r[3]:.2f}; lines a mm2 {r[4]:.0f}")
        print("   mean z of lines by length <50, 50-100, 100-200, 200-300, 300-500, >500 um:", [f"{Z[(LEN >= lo) & (LEN < hi)].mean():+.2f} ({((LEN >= lo) & (LEN < hi)).sum()})" for lo, hi in ((0, 50), (50, 100), (100, 200), (200, 300), (300, 500), (500, 9999))])
        print(f"   joints of three: the two brightest arms are the straightest pair in {np.mean(tops):.2f} (chance .33); z of the arms, brightest first {np.round(arms3.mean(0), 2)}; the line that goes on {by[:, 0].mean():+.2f} (its two arms differ by {by[:, 1].mean():.2f}), the third arm {by[:, 2].mean():+.2f}")


if __name__ == "__main__": main()
