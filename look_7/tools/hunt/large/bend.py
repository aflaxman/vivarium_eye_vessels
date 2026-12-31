from n7_whorls import *
from lib import REAL1, MADE1, auc
def f(a):
    m = middle(a); D = outside(m); R, al = ridge(a); o = D > .05; thr = np.quantile(R[D > .1], .85); s = lambda q, y, x: ndi.map_coordinates(q, [y, x], order=1, mode='constant')
    nx, ny = -np.sin(al), np.cos(al); top = (R > thr) & (R >= s(R, YY - ny, XX + nx)) & (R >= s(R, YY + ny, XX - nx)) & (D > .1); y, x = np.argwhere(top).T.astype(float); t = al[top]
    c, z = R * np.cos(2 * al), R * np.sin(2 * al)
    def at(v, u):   # direction (doubled angle, against the line at the start) at v px along and u px across
        X, Y = x + v * np.cos(t) - u * np.sin(t), y - v * np.sin(t) - u * np.cos(t); return (s(c, Y, X) + 1j * s(z, Y, X)) * np.exp(-2j * t)
    def turn(u, v0, v1):   # sine of the doubled turn of the line that runs u px beside, from v0 to v1, weighted by its strength
        p, q = at(v0, u), at(v1, u); w = np.abs(p) * np.abs(q); return np.imag(q * np.conj(p)) / np.maximum(w, 1e-9), np.minimum(np.abs(p), np.abs(q)), np.real(q * np.conj(p)) / np.maximum(w, 1e-9)
    b0, w0, c0 = turn(0, -5, 5); r = []
    for u in (6, 7, 8, 9, 11, 14):
        S = W = A = B = 0.
        for e in (1, -1):
            b, w, k = turn(e * u, -5, 5); g = (w > .5 * thr) & (w0 > .5 * thr) & (k > 0) & (c0 > 0); S += (b0[g] * b[g]).sum(); A += (b0[g]**2).sum(); B += (b[g]**2).sum()
        r.append(S / np.sqrt(A * B))
    ba, wa, ka = turn(0, -9, -1); bb, wb, kb = turn(0, 1, 9); g = (wa > .5 * thr) & (wb > .5 * thr) & (ka > 0) & (kb > 0); r.append(np.corrcoef(ba[g], bb[g])[0, 1])
    return r
# test: rings about one point must give + everywhere
q = np.hypot(YY - 150, XX - 20); T = 60 + 60 * np.cos(2 * np.pi * q / 8); T[np.hypot(YY - 150, XX - 230) < 45] = 0; print('drawn rings, 80 um apart (beside 60, 70, 80, 90, 110, 140 um; own line before/after):', np.round(f(T), 2))
R, M = np.array([f(load(p)) for p in REAL1]), np.array([f(load(p)) for p in MADE1]); np.set_printoptions(precision=3, suppress=True, linewidth=180)
print('do neighbours bend together? real', R.mean(0), 'sd', R.std(0, ddof=1)); print('                            made', M.mean(0), 'sd', M.std(0, ddof=1)); print('AUC', np.array([auc(R[:, j], M[:, j]) for j in range(R.shape[1])]))
