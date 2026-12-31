from base import *
yy, xx = np.mgrid[0:300, 0:300]
def binmean(q, by, n):
    c = np.bincount(by, minlength=n); s = np.bincount(by, q, minlength=n); return (s / np.maximum(c, 1))[by]
E = [0, 6, 12, 18, 25, 35, 50, 70, 100]
def f(p):
    a = load(p); u = load(p.replace('_deep', '_upper')); m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100
    th = ndi.gaussian_filter(u, 3) - ndi.gaussian_filter(u, 12); wide = ndi.binary_dilation(th > np.quantile(th[D > .3], .9), iterations=3)
    o = (D > .1) & ~wide; Ra = hessian_ridge(a, 1.5)[0]; Ru = hessian_ridge(u, 1.5)[0]; s = 5
    w = ndi.gaussian_filter(o * 1.0, s, mode='constant'); G = lambda q: ndi.gaussian_filter(q * o, s, mode='constant'); ok = (D > .3) & (w > .3); r = []
    d = np.minimum((D[ok] * 10).astype(int), 13)
    for q, R in ((a, Ra), (u, Ru)):
        C = (G(R) / np.maximum(G(q), 1e-3))[ok]; C = C / C.mean(); C = C - binmean(C, d, 14); Z = np.zeros((300, 300)); Z[ok] = C; r.append(Z)
    F = [np.fft.fft2(z, (600, 600)) for z in r + [ok * 1.0]]; n = np.fft.ifft2(abs(F[2])**2).real; c = np.fft.ifft2(F[0] * np.conj(F[1])).real
    oy = np.fft.fftfreq(600, 1 / 600)[:, None] * np.ones((1, 600)); ox = np.fft.fftfreq(600, 1 / 600)[None] * np.ones((600, 1)); dd = np.hypot(oy, ox); out = []
    for sel in (dd > -1, np.abs(oy) < np.abs(ox) * .41, np.abs(ox) < np.abs(oy) * .41):
        out.append([c[(dd >= e0) & (dd < e1) & sel].sum() / n[(dd >= e0) & (dd < e1) & sel].sum() if e0 or sel.all() else c[0, 0] / n[0, 0] for e0, e1 in zip(E[:-1], E[1:])])
    return np.array(out) * 1e4
np.set_printoptions(precision=1, suppress=True, linewidth=180); print('distance px', E)
for k, L in (('real', REAL1), ('made', MADE1)):
    T = np.array([f(p) for p in L]); print(k, 'shared covariance x 1e4, all'); print(T.mean(0)[0]); print(' along the rows', T.mean(0)[1]); print(' down the rows', T.mean(0)[2])
