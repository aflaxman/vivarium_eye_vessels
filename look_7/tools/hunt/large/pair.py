from base import *
import pickle, sys, time
S = np.arange(0, 25, 2); T = np.arange(0, 25, 2)   # along the line, across it, in px (both signs are folded)
def maps(a, seed=0, n=5000):
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; R, al, _ = hessian_ridge(a, 1.5); o = D > .05
    base = R[D > .1].mean(); thr = np.quantile(R[D > .1], .85)
    # tops of lines: strong places that are the highest across the line within 1 px
    nx, ny = -np.sin(al), np.cos(al)   # normal in (x, up)
    yy, xx = np.mgrid[0:300, 0:300]; samp = lambda q, y, x: ndi.map_coordinates(q, [y, x], order=1, mode='constant')
    top = (R > thr) & (R >= samp(R, yy - ny, xx + nx)) & (R >= samp(R, yy + ny, xx - nx)) & (D > .1)
    P = np.argwhere(top); rng = np.random.default_rng(seed); P = P[rng.permutation(len(P))[:n]]; py, px = P[:, 0].astype(float), P[:, 1].astype(float); t = al[P[:, 0], P[:, 1]]
    c2, s2 = R * np.cos(2 * al), R * np.sin(2 * al); out = np.zeros((4, len(S), len(T)))
    for i, s in enumerate(S):
        for j, u in enumerate(T):
            num = den = sgn = dn = 0.
            for es in ((1, -1) if s else (1,)):
                for eu in ((1, -1) if u else (1,)):
                    x = px + es * s * np.cos(t) - eu * u * np.sin(t); y = py - es * s * np.sin(t) - eu * u * np.cos(t)
                    ok = (x >= 0) & (x <= 299) & (y >= 0) & (y <= 299); ok[ok] = o[np.rint(y[ok]).astype(int), np.rint(x[ok]).astype(int)]
                    yi, xi = np.rint(y[ok]).astype(int), np.rint(x[ok]).astype(int); w = R[yi, xi]; d = 2 * (al[yi, xi] - t[ok])
                    num += (w * np.cos(d)).sum(); den += w.sum(); dn += ok.sum()
                    # direction expected if both lie on one circle: turned by twice the angle of the offset
                    ph = 2 * np.arctan2(eu * u, es * s); sgn += (w * np.cos(d - 2 * ph)).sum()
            out[:, i, j] = [den / max(dn, 1) / base, num / max(den, 1e-9), sgn / max(den, 1e-9), num / max(dn, 1) / base]
    return out
if __name__ == '__main__':
    k = int(sys.argv[1]); t = time.time(); L = [('real', i, p) for i, p in enumerate(REAL1)] + [('made', i, p) for i, p in enumerate(MADE1)]
    pickle.dump([(nm, i, maps(load(p), n=2500)) for j, (nm, i, p) in enumerate(L) if j % 2 == k], open(f'pair_{k}.pkl', 'wb')); print(k, time.time() - t)
