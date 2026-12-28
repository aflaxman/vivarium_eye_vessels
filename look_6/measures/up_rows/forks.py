"""How branches leave: python forks.py NAME=PICTURE ...   At every joint of the trace with three arms of 80 um or more: how far the two straightest arms are from a straight line (deflection, degrees), the angle between the third arm and the nearer of them, and the mean turn of the trace over 100 um away from joints."""
import sys
sys.path.insert(0, "SCRATCH/agents/up_rows/scripts")
from larger import *


def forks_of(s, reach=16):
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; joint = s & (nb >= 3); fat = nd.binary_dilation(joint, np.ones((3, 3))); jl, n = nd.label(fat, np.ones((3, 3))); free = s & ~fat; out = []; h, w = s.shape
    for k in range(1, n + 1):
        core = jl == k; cy, cx = np.argwhere(core & joint).mean(0) if (core & joint).any() else np.argwhere(core).mean(0)
        y0, x0 = int(cy), int(cx); b = reach + 6; ys, xs = slice(max(0, y0 - b), y0 + b + 1), slice(max(0, x0 - b), x0 + b + 1); sub = s[ys, xs] & ~nd.binary_dilation(core[ys, xs], np.ones((3, 3))); lab, m = nd.label(sub, np.ones((3, 3))); touch = np.unique(lab[nd.binary_dilation(core[ys, xs], np.ones((3, 3)), iterations=2) & (lab > 0)]); arms = []
        for t in touch:
            p = np.argwhere(lab == t) + [ys.start, xs.start]; d = np.hypot(p[:, 0] - cy, p[:, 1] - cx)
            if d.max() < reach - 1: continue
            q = p[np.abs(d - reach) < 1.5]
            if len(q): v = q.mean(0) - [cy, cx]; arms.append(np.arctan2(v[0], v[1]))
        if len(arms) != 3: continue
        a = np.array(arms); pairs = [(0, 1, 2), (0, 2, 1), (1, 2, 0)]; ang = lambda i, j: abs((a[i] - a[j] + np.pi) % (2 * np.pi) - np.pi); best = max(pairs, key=lambda q: ang(q[0], q[1])); defl = 180 - np.degrees(ang(best[0], best[1])); side = np.degrees(min(ang(best[2], best[0]), ang(best[2], best[1]))); out.append((defl, side))
    return np.array(out).reshape(-1, 2)


if __name__ == "__main__":
    kinds = {}
    for a in sys.argv[1:]:
        n, f = a.split("=", 1)
        if f.endswith(".npz"):
            from st_count import of_field
            s = of_field(f)[0]
        else: s = larger(G(f))[4]
        v = forks_of(s); kinds.setdefault(n.split("_")[0], []).append(v)
    for k, v in kinds.items():
        q = np.concatenate(v); print(f"{k:8s} forks a picture {len(q)/len(v):5.1f} | deflection of the trunk: quartiles " + " ".join(f"{z:5.1f}" for z in np.percentile(q[:, 0], (25, 50, 75))) + " | angle of the branch: " + " ".join(f"{z:5.1f}" for z in np.percentile(q[:, 1], (25, 50, 75))) + f" | per picture medians sd {np.std([np.median(z[:,0]) for z in v], ddof=1):4.1f} {np.std([np.median(z[:,1]) for z in v], ddof=1):4.1f}")
