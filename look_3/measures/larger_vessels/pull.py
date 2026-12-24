"""Saved nets whose vessels are drawn a little towards every branch that leaves them: python pull.py DESIGN.json NET,NET FOLDER UM,UM [RADIUS_UM]"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
from scipy.spatial import cKDTree


def feet(nd, sg, least=9.0):
    """Places where a branch leaves a wider vessel: x, y and the direction (unit) of the branch over its first 50 um, and its lumen over that of the vessel."""
    x, y = nd.x.to_numpy(), nd.y.to_numpy(); g = sg[sg.role.isin((0, 1, 2, 3)) & (2000 * sg.radius >= least)]; a, b, r, kind = g.a.to_numpy(), g.b.to_numpy(), g.radius.to_numpy(), g.kind.to_numpy(); at = {}
    for i, (p, q) in enumerate(zip(a, b)): at.setdefault(p, []).append(i); at.setdefault(q, []).append(i)
    out = []
    for n, e in at.items():
        if len(e) != 3: continue
        e = sorted(e, key=lambda i: r[i]); s, wide = e[0], e[1]
        if r[s] > 0.95 * r[wide]: continue  # a fork of equals has no vessel that goes on
        prev, m, i, way = n, a[s] if b[s] == n else b[s], s, 0.0
        while way < 0.05:
            way += np.hypot(x[m] - x[prev], y[m] - y[prev]); f = [j for j in at.get(m, []) if j != i]
            if len(f) != 1: break
            i = f[0]; prev, m = m, a[i] if b[i] == m else b[i]
        d = np.hypot(x[m] - x[n], y[m] - y[n])
        if d > 0.015: out.append((x[n], y[n], (x[m] - x[n]) / d, (y[m] - y[n]) / d, r[s] / r[wide]))
    return np.array(out)


def pulled(nd, sg, um, radius=0.11):
    f = feet(nd, sg); x, y = nd.x.to_numpy().copy(), nd.y.to_numpy().copy(); tree = cKDTree(np.c_[x, y]); dx, dy = np.zeros(len(x)), np.zeros(len(x))
    for fx, fy, ux, uy, ratio in f:
        n = np.array(tree.query_ball_point((fx, fy), radius)); w = um / 1000 * min(1.0, ratio / 0.6) * (1 - np.hypot(x[n] - fx, y[n] - fy) / radius); dx[n] += w * ux; dy[n] += w * uy
    out = nd.copy(); out["x"], out["y"] = x + dx, y + dy; return out, len(f)


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folder = Path(sys.argv[3]); folder.mkdir(exist_ok=True); x = {n: v[1] for n, v in design["vary"].items()}; _, c = split15(design, x); radius = float(sys.argv[5]) / 1000 if len(sys.argv) > 5 else 0.11
    for net in sys.argv[2].split(","):
        nd, sg, meta, grid = pickle.load(open(f"/dev/shm/look2/nets_32/{net}.pkl", "rb")); e = net.rsplit("_", 1)[1]
        for um in (float(v) for v in sys.argv[4].split(",")):
            moved, count = pulled(nd, sg, um, radius); pic = as_print(pictured((moved, sg, meta, grid), camera(c), 5)); stem = f"p{um:.0f}_{e}"; Image.fromarray(pic).save(folder / f"{stem}.png"); (folder / f"{stem}.json").write_text(json.dumps({"eye": e, "k": stem, "x": {}, "numbers": {**numbers14(pic, "pl"), "cells about": about_the_middle(pic)}})); print(stem, count, "feet", flush=True)
