from base import *
import pickle, sys, time
from scipy.signal import fftconvolve as fc
yy, xx = np.mgrid[0:300, 0:300]
def smap(W, al, o, r0, r1):
    n = int(r1); y, x = np.mgrid[-n:n+1, -n:n+1]; r = np.hypot(y, x); w = ((r >= r0) & (r <= r1)) / np.maximum(r, 1); k = w * np.exp(-2j * np.arctan2(-y, x))
    return fc(W * np.exp(2j * al) * o, k, mode='same').real / np.maximum(fc(W * o, w, mode='same'), 1e-9), fc(o * 1.0, w, mode='same') > .85 * w.sum()
def pk(q, ok, d=25): return np.sort(q[(q == ndi.maximum_filter(q, size=d)) & ok])[::-1]
def feats(a):
    F = {}; m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; o = ~m; R, al, _ = hessian_ridge(a, 1.5); base = D > .1
    thr = np.quantile(R[base], .7); B = (R > thr) * 1.0; cap = np.minimum(R, np.quantile(R[base], .8))
    for nm, W in (('R', R), ('bin', B), ('cap', cap)):
        for r0, r1 in ((3, 5), (5, 7), (7, 10), (10, 14), (14, 20), (3, 15)):
            S, w = smap(W, al, o, r0, r1); ok = base & w; F[f'{nm}_ring_{r0}_{r1}'] = pk(-S, ok)[:10].mean(); F[f'{nm}_star_{r0}_{r1}'] = pk(S, ok)[:10].mean(); F[f'{nm}_sd_{r0}_{r1}'] = S[ok].std(); F[f'{nm}_ringz_{r0}_{r1}'] = F[f'{nm}_ring_{r0}_{r1}'] / F[f'{nm}_sd_{r0}_{r1}']
    S, w = smap(R, al, o, 3, 15)
    for e0, e1 in ((.1, .4), (.4, .8), (.8, 2)):
        ok = w & (D > e0) & (D <= e1); v = -S[ok]; F[f'p999_{e0}'] = np.percentile(v, 99.5); F[f'n33_{e0}'] = ((-S == ndi.maximum_filter(-S, size=25)) & ok & (-S > .33)).sum() / ok.sum() * 1e4
    ok = w & base; P = np.argwhere((-S == ndi.maximum_filter(-S, size=25)) & ok); v = np.array([-S[tuple(q)] for q in P]); P = P[np.argsort(-v)[:10]]
    # rings of grey about these ten places, against the mean outside
    r = [np.hypot(yy - p[0], xx - p[1]) for p in P]
    for i, (e0, e1) in enumerate(((0, 2.5), (2.5, 5), (5, 8), (8, 11), (11, 15), (15, 20))): F[f'grey_about_{e0}_{e1}'] = np.mean([a[(q >= e0) & (q < e1)].mean() for q in r]) / a[base].mean(); F[f'R_about_{e0}_{e1}'] = np.mean([R[(q >= e0) & (q < e1)].mean() for q in r]) / R[base].mean()
    return F
if __name__ == '__main__':
    k = int(sys.argv[1]); n = 2; t = time.time(); L = [('real', i, p) for i, p in enumerate(REAL1)] + [('made', i, p) for i, p in enumerate(MADE1)]
    pickle.dump([(nm, i, feats(load(p))) for j, (nm, i, p) in enumerate(L) if j % n == k], open(f'whorl2_{k}.pkl', 'wb')); print(k, time.time() - t)
