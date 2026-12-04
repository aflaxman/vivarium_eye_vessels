import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent.parent / 'attack_work'))
"""X7 (fault 15), from the attacker's K1 with the swing and the warp as arguments.
K1: A7 asks for a capillary length over chord of at least 1.10 and names units (1.12) as the
design that meets it. Units' vessels between junctions pass through several mesh points; in the
honeycomb of 3.1 a vessel between two junctions is one straight edge. What does step 9 of 3.2
give on that mesh? (Rounded corners 0.4 / 0.15 twice; swing of 0.05 of the length times
sin(pi t) to a hashed side; a two-component noise of 4.5 um, wavelengths 0.045 to 0.14 mm;
pieces of at most 10 um.) With and without a tenth of the length taken out first, which makes
two-edge vessels with a bend.
"""
import json
import numpy as np
import speclib as sl
from tissue import hash01

def build(removed_share, seed, SWING=0.05, WARP=0.0045, WAVES=(0.045, 0.14)):
    n0 = (26.0 / sl.P["foam_length"]) ** 2
    mesh = sl.plexus_mesh(seed, 500, (-1.5, 1.5, -1.5, 1.5), lambda xy: np.full(len(xy), n0), lambda xy: np.zeros(len(xy)), lambda xy: np.ones(len(xy)),
                          lambda xy: np.zeros(len(xy), np.int64))
    V, R = mesh["vertex"], mesh["edges"]
    used = np.unique(R); remap = np.full(len(V), -1); remap[used] = np.arange(len(used)); xy = V[used].copy(); e = remap[R]
    rng = np.random.default_rng(seed)
    alive = np.ones(len(e), bool)
    if removed_share > 0:           # a stand-in for step 7: edges go at random, none from a junction that already lost one
        deg = np.bincount(e.ravel(), minlength=len(xy)); lost = np.zeros(len(xy), bool)
        for k in rng.permutation(len(e)):
            if alive.sum() <= (1 - removed_share) * len(e): break
            a, b = e[k]
            if deg[a] == 3 and deg[b] == 3 and not lost[a] and not lost[b]:
                alive[k] = False; lost[a] = lost[b] = True
    e = e[alive]
    deg = np.bincount(e.ravel(), minlength=len(xy))
    for _ in range(2):              # corners
        total = np.zeros_like(xy); np.add.at(total, e[:, 0], xy[e[:, 1]]); np.add.at(total, e[:, 1], xy[e[:, 0]])
        mean = total / np.maximum(deg, 1)[:, None]
        pull = np.where(deg == 2, 0.4, np.where(deg == 3, 0.15, 0.0))[:, None]
        xy = xy + pull * (mean - xy)
    # strands: chains through junctions with two vessels
    nbr = [[] for _ in range(len(xy))]
    for k, (a, b) in enumerate(e):
        nbr[a].append((b, k)); nbr[b].append((a, k))
    seen = np.zeros(len(e), bool); ratios, lengths = [], []
    inner = lambda p: (np.abs(p) < 1.0).all()
    for k0, (a0, b0) in enumerate(e):
        if seen[k0] or deg[a0] == 2 and deg[b0] == 2: continue
        for start, nxt in ((a0, b0), (b0, a0)):
            if deg[start] == 2 or seen[k0]: continue
            path = [start, nxt]; seen[k0] = True; prev, cur = start, nxt
            while deg[cur] == 2:
                (n1, k1), (n2, k2) = nbr[cur]
                n_, k_ = (n1, k1) if n1 != prev or k1 != k0 and seen[k1] is False else (n2, k2)
                if n_ == prev: n_, k_ = (n2, k2) if (n1, k1) == (n_, k_) else (n1, k1)
                seen[k_] = True; path.append(n_); prev, cur = cur, n_
            pts = xy[path]
            if not inner(pts[0]) or not inner(pts[-1]): continue
            # centripetal Catmull-Rom through the nodes of the vessel (a vessel of two nodes is its chord)
            if len(pts) > 2:
                P = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]]); curve = []
                for s in range(1, len(P) - 2):
                    p0, p1, p2, p3 = P[s - 1], P[s], P[s + 1], P[s + 2]
                    t0 = 0.0; t1 = t0 + np.hypot(*(p1 - p0)) ** 0.5; t2 = t1 + np.hypot(*(p2 - p1)) ** 0.5; t3 = t2 + np.hypot(*(p3 - p2)) ** 0.5
                    tt = np.linspace(t1, t2, 12, endpoint=False)[:, None]
                    A1 = (t1 - tt) / (t1 - t0) * p0 + (tt - t0) / (t1 - t0) * p1; A2 = (t2 - tt) / (t2 - t1) * p1 + (tt - t1) / (t2 - t1) * p2; A3 = (t3 - tt) / (t3 - t2) * p2 + (tt - t2) / (t3 - t2) * p3
                    B1 = (t2 - tt) / (t2 - t0) * A1 + (tt - t0) / (t2 - t0) * A2; B2 = (t3 - tt) / (t3 - t1) * A2 + (tt - t1) / (t3 - t1) * A3
                    curve.append((t2 - tt) / (t2 - t1) * B1 + (tt - t1) / (t2 - t1) * B2)
                base = np.vstack(curve + [pts[-1:]])
            else:
                base = pts
            seglen = np.hypot(*np.diff(base, axis=0).T); L = seglen.sum()
            npiece = max(int(np.ceil(L / 0.010)), 1)
            s = np.linspace(0, L, npiece + 1); cum = np.r_[0, np.cumsum(seglen)]
            c = np.column_stack([np.interp(s, cum, base[:, 0]), np.interp(s, cum, base[:, 1])])
            tangent = np.gradient(c, axis=0); normal = np.column_stack([-tangent[:, 1], tangent[:, 0]]); normal /= np.maximum(np.hypot(*normal.T), 1e-12)[:, None]
            side = 1.0 if hash01(seed, 55, np.int64(k0)) < 0.5 else -1.0
            c = c + side * SWING * L * np.sin(np.pi * s / L)[:, None] * normal
            warp = WARP * np.column_stack([sl.spec_noise(seed, 56, c, WAVES[0], WAVES[1]), sl.spec_noise(seed, 57, c, WAVES[0], WAVES[1])])
            ends = np.sin(np.pi * s / L)[:, None] ** 0.25          # the junctions stay where they are
            c = c + warp - warp[[0]] * (1 - s / L)[:, None] - warp[[-1]] * (s / L)[:, None] if True else c
            length = np.hypot(*np.diff(c, axis=0).T).sum(); chord = np.hypot(*(c[-1] - c[0]))
            if chord > 1e-6:
                ratios.append(length / chord); lengths.append(length)
    r, L = np.array(ratios), np.array(lengths)
    return dict(vessels=int(len(r)), length_um_mean=float(1e3 * L.mean()), length_over_chord_mean=float(r.mean()), by_length=float((r * L).sum() / L.sum()),
                median=float(np.median(r)), share_above_1_10=float((r > 1.10).mean()))

import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "attack_work"))
out = {}
for swing, warp_um, waves in ((0.05, 4.5, (0.045, 0.14)), (0.10, 4.5, (0.045, 0.14)), (0.15, 4.5, (0.045, 0.14)), (0.20, 4.5, (0.045, 0.14)), (0.05, 7.0, (0.045, 0.14)), (0.05, 9.0, (0.045, 0.14)),
                              (0.10, 7.0, (0.045, 0.14)), (0.12, 6.0, (0.045, 0.14)), (0.15, 6.0, (0.045, 0.14)), (0.10, 6.0, (0.03, 0.10)), (0.05, 6.0, (0.03, 0.10))):
    runs = [build(0.10, 8100 + s, swing, 1e-3 * warp_um, waves) for s in range(2)]
    row = {k: float(np.mean([r_[k] for r_ in runs])) for k in runs[0]}
    out[f"swing {swing} warp {warp_um} um waves {waves}"] = row
    print(f"swing {swing:.2f} of the length, warp {warp_um:.1f} um at {waves} mm: length over chord {row['length_over_chord_mean']:.3f} per vessel, {row['by_length']:.3f} by length, median {row['median']:.3f}, above 1.10: {100*row['share_above_1_10']:.0f} % (vessel {row['length_um_mean']:.0f} um)")
json.dump(out, open("x7_courses.json", "w"), indent=1)
