"""What lies at the bright knots of the rim: python knots.py NET.pkl PICTURE.png ...  Local maxima above 200 in the band -40 to 100 um about the dark middle; the pieces of the net within 12 um of them by role, as length (um) within the slab, beside the same at random places of the band."""
import sys, os, pickle
sys.path[:0] = ["/dev/shm/look2"]; sys.path.insert(0, "/dev/shm/look2/src_p")
from larger import *
from scipy.spatial import cKDTree
ROLE = {0: "drawn", 1: "stem", 2: "arteriole", 3: "venule", 4: "art. between", 5: "ven. between", 6: "collecting", 7: "capillary", 8: "ring", 9: "innermost", 10: "radial", 11: "cap. between"}
tot = {}; base = {}; cnt = 0; cb = 0
for net, pic in zip(sys.argv[1::2], sys.argv[2::2]):
    n, s, about, grid = pickle.load(open(net, "rb")); raw = G(pic); p = at_the_tissue(raw, REF).astype(float); m, _, _ = middle_of(p); big = nd.zoom(p, 4, order=3); m = nd.zoom(m.astype(float), big.shape[0] / m.shape[0], order=1) > 0.5; d = np.where(m, -nd.distance_transform_edt(m), nd.distance_transform_edt(~m)) * 2.5; band = (d > -40) & (d < 100); g = nd.gaussian_filter(big, 1.2); top = (g == nd.maximum_filter(g, 13)) & band & (g > 205); ys, xs = np.nonzero(top); rnd = np.argwhere(band)[np.random.default_rng(0).integers(0, band.sum(), 400)]
    x, y = n["x"].to_numpy(), n["y"].to_numpy(); z = n["depth"].to_numpy(); a, b = s["a"].to_numpy(), s["b"].to_numpy(); mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2; near = np.hypot(mx, my) < 0.9; mx, my, role = mx[near], my[near], s["role"].to_numpy()[near]; l = 1000 * np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)[near]; dz = 1000 * np.abs(z[a] - z[b])[near]; zz = 1000 * ((z[a] + z[b]) / 2)[near]; T = cKDTree(np.column_stack([mx, my])); to = lambda yy, xx: np.column_stack([(xx + .5) * 2.5e-3 - 1.5, 1.5 - (yy + .5) * 2.5e-3])
    for where, store in ((to(ys, xs), tot), (to(rnd[:, 0], rnd[:, 1]), base)):
        for q in T.query_ball_point(where, 0.012):
            for r in np.unique(role[q]): k = np.array(q)[role[q] == r]; v = store.setdefault(int(r), [0, 0.0, 0.0]); v[0] += 1; v[1] += l[k].sum(); v[2] += dz[k].sum()
    cnt += len(ys); cb += len(rnd); print(pic.split("/")[-1], len(ys), "knots")
print(f"{cnt} knots, {cb} random places; role: share of places that have it, um of vessel there, um of depth it goes through")
for r in sorted(set(tot) | set(base)): t, q = tot.get(r, [0, 0, 0]), base.get(r, [0, 0, 0]); print(f"{ROLE[r]:14s} knots {t[0]/cnt:5.2f} {t[1]/cnt:6.1f} {t[2]/cnt:6.1f} | random {q[0]/cb:5.2f} {q[1]/cb:6.1f} {q[2]/cb:6.1f}")
