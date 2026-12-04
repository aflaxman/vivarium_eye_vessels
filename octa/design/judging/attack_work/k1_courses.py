"""K1: A7 asks for a capillary length over chord of at least 1.10 and names units (1.12) as the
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

def build(removed_share, seed):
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
            c = c + side * 0.05 * L * np.sin(np.pi * s / L)[:, None] * normal
            warp = 0.0045 * np.column_stack([sl.spec_noise(seed, 56, c, 0.045, 0.14), sl.spec_noise(seed, 57, c, 0.045, 0.14)])
            ends = np.sin(np.pi * s / L)[:, None] ** 0.25          # the junctions stay where they are
            c = c + warp - warp[[0]] * (1 - s / L)[:, None] - warp[[-1]] * (s / L)[:, None] if True else c
            length = np.hypot(*np.diff(c, axis=0).T).sum(); chord = np.hypot(*(c[-1] - c[0]))
            if chord > 1e-6:
                ratios.append(length / chord); lengths.append(length)
    r, L = np.array(ratios), np.array(lengths)
    return dict(vessels=int(len(r)), length_um_mean=float(1e3 * L.mean()), length_over_chord_mean=float(r.mean()), by_length=float((r * L).sum() / L.sum()),
                median=float(np.median(r)), share_above_1_10=float((r > 1.10).mean()))
out = {}
for share in (0.0, 0.10):
    runs = [build(share, 8100 + s) for s in range(2)]
    out[f"removed {share}"] = {k: float(np.mean([r_[k] for r_ in runs])) for k in runs[0]}
    print(f"removed {share}", {k: round(v, 3) for k, v in out[f"removed {share}"].items()})
json.dump(out, open("k1_courses.json", "w"), indent=1)

# K2: the terminal arterioles of the deep bed (5.2, item 5): how far in the plane from the nearest feeding place of bed 2?
rng = np.random.default_rng(5)
g = np.arange(-3, 3, 0.25) + 0.125; X, Y = np.meshgrid(g, g); I, J = np.meshgrid(np.arange(len(g)), np.arange(len(g)))
P = np.column_stack([X.ravel(), Y.ravel()]); r_ = 0.2 * 0.25 * np.sqrt(rng.random(len(P))); a_ = 2 * np.pi * rng.random(len(P)); P = P + np.column_stack([r_ * np.cos(a_), r_ * np.sin(a_)])
feed2 = P[((I + J) % 2 == 0).ravel()]
gd = np.arange(-2, 2, 0.20) + 0.1; XD, YD = np.meshgrid(gd, gd); Q = np.column_stack([XD.ravel(), YD.ravel()]); rq = 0.2 * 0.20 * np.sqrt(rng.random(len(Q))); aq = 2 * np.pi * rng.random(len(Q)); Q = Q + np.column_stack([rq * np.cos(aq), rq * np.sin(aq)])
from scipy.spatial import cKDTree
d, j = cKDTree(feed2).query(Q)
dive = 0.075        # d = max(20 um, 2 |z1 - z0|) with 37 um between beds 2 and 3
flat = np.maximum(d - dive, 0.0)
per_feed = np.bincount(j, minlength=len(feed2)); inner = (np.abs(feed2) < 1.9).all(axis=1)
k2 = dict(deep_feeding_places_per_mm2=float(len(Q) / 16.0), bed2_feeding_places_per_mm2=float(inner.sum() / 3.8**2), terminal_arterioles_per_diving_arteriole_mean_max=[float(per_feed[inner].mean()), int(per_feed[inner].max())],
          length_in_plane_um_median_p90_max=[float(1e3 * np.median(d)), float(1e3 * np.percentile(d, 90)), float(1e3 * d.max())],
          straight_run_at_the_depth_of_bed_3_um_median_p90=[float(1e3 * np.median(flat)), float(1e3 * np.percentile(flat, 90))],
          terminal_arteriole_mm_per_mm2=float(d.sum() / 16.0), of_it_level_in_the_plane_of_bed_3=float(flat.sum() / 16.0), in_a_3_mm_field=int(round(len(Q) / 16.0 * 9)))
print(json.dumps(k2, indent=1)); json.dump(k2, open("k2_terminal_arterioles.json", "w"), indent=1)
