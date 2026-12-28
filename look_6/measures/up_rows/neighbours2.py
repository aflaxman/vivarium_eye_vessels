"""The neighbours across a fine thread in fine steps: python neighbours2.py KIND=PIC ...   for every step: how many crest places there are for what chance gives, those within 25 degrees of its way, and those at 50 degrees and more"""
import sys
sys.path[:0] = ["SCRATCH/agents/up_rows/scripts"]
from neighbours import *
E = (12, 18, 22, 26, 30, 34, 38, 42, 46, 50, 55, 60, 70, 80, 100, 130)


def fine(raw):
    yy, xx, t, co, field, soft = crests(raw); P = np.c_[yy, xx] * UM; tree = cKDTree(P); rng = np.random.default_rng(3); pick = rng.permutation(len(P))[:6000]; dens = len(P) / (field.sum() * UM**2); near = tree.query_ball_point(P[pick], E[-1])
    i = np.repeat(pick, [len(q) for q in near]); j = np.concatenate([np.array(q, int) for q in near]); d = P[j] - P[i]; r = np.hypot(*d.T); off = np.abs((np.arctan2(d[:, 0], d[:, 1]) - t[i] + np.pi / 2) % np.pi - np.pi / 2); ok = (off > np.radians(65)) & (r > 5); i, j, r = i[ok], j[ok], r[ok]; diff = np.degrees(np.abs((t[j] - t[i] + np.pi / 2) % np.pi - np.pi / 2)); out = []
    # what chance gives: the same sector, over the part of it that lies in the field, by rotating nothing: area times density
    for lo, hi in zip(E[:-1], E[1:]):
        area = np.pi * (hi**2 - lo**2) * 50 / 180; k = (r >= lo) & (r < hi); n = len(pick) * area * dens; out += [k.sum() / n, (k & (diff < 25)).sum() / n / (25 / 90), (k & (diff > 50)).sum() / n / (40 / 90)]
    return out


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]:
        n, f = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(fine(G(f)))
    print("um from     " + "".join(f"{q:6d}" for q in E[:-1]))
    for name, a in (("all", 0), ("parallel", 1), ("steep", 2)):
        for k, v in kinds.items():
            v = np.array(v).reshape(len(v), -1, 3); print(f"{name:9s}{k:4s}" + "".join(f"{q:6.2f}" for q in v.mean(0)[:, a]))
            if k == "pr": print(f"{'':9s} sd " + "".join(f"{q:6.2f}" for q in v.std(0, ddof=1)[:, a]))
