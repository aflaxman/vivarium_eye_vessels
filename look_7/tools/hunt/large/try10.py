from base import *
import pickle
yy, xx = np.mgrid[0:300, 0:300]
def binmean(q, by, n):
    c = np.bincount(by, minlength=n); s = np.bincount(by, q, minlength=n); return (s / np.maximum(c, 1))[by]
def f(p):
    F = {}; a = load(p); u = load(p.replace('_deep', '_upper'))
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100
    th = ndi.gaussian_filter(u, 3) - ndi.gaussian_filter(u, 12); wide = ndi.binary_dilation(th > np.quantile(th[D > .3], .9), iterations=3)
    o = (D > .1) & ~wide; Ra = hessian_ridge(a, 1.5)[0]; Ru = hessian_ridge(u, 1.5)[0]; s = 8
    w = ndi.gaussian_filter(o * 1.0, s, mode='constant'); G = lambda q: ndi.gaussian_filter(q * o, s, mode='constant'); ok = (D > .3) & (w > .3)
    A, U = (G(Ra) / np.maximum(G(a), 1e-3))[ok], (G(Ru) / np.maximum(G(u), 1e-3))[ok]; A = A / A.mean(); U = U / U.mean()
    d = np.minimum((D[ok] * 10).astype(int), 13); y = yy[ok] // 10; x = xx[ok] // 10; cc = lambda p, q: np.corrcoef(p, q)[0, 1]
    F['plain'] = cc(A, U); A1, U1 = A - binmean(A, d, 14), U - binmean(U, d, 14); F['less D'] = cc(A1, U1)
    A2, U2 = A - binmean(A, y, 30), U - binmean(U, y, 30); F['less rows'] = cc(A2, U2); F['row profiles'] = cc(binmean(A, y, 30), binmean(U, y, 30)); F['row profile sd deep'] = binmean(A, y, 30).std(); F['row profile sd upper'] = binmean(U, y, 30).std()
    A3, U3 = A2 - binmean(A2, x, 30), U2 - binmean(U2, x, 30); F['less rows, columns'] = cc(A3, U3); A4, U4 = A1 - binmean(A1, y, 30), U1 - binmean(U1, y, 30); F['less D, rows'] = cc(A4, U4)
    # shared part: covariance, as a share of the spread
    F['shared sd'] = np.sign(np.cov(A, U)[0, 1]) * np.sqrt(abs(np.cov(A, U)[0, 1])); F['shared sd less D'] = np.sign(np.cov(A1, U1)[0, 1]) * np.sqrt(abs(np.cov(A1, U1)[0, 1]))
    # the mean by rows of the crispness: top 0.5, middle, bottom 0.5
    yv = yy[ok]; F['deep top'] = A[yv < 50].mean(); F['deep mid'] = A[(yv >= 100) & (yv < 200)].mean(); F['deep bottom'] = A[yv >= 250].mean(); F['upper top'] = U[yv < 50].mean(); F['upper mid'] = U[(yv >= 100) & (yv < 200)].mean(); F['upper bottom'] = U[yv >= 250].mean()
    xv = xx[ok]; F['deep left'] = A[xv < 50].mean(); F['deep right'] = A[xv >= 250].mean(); F['upper left'] = U[xv < 50].mean(); F['upper right'] = U[xv >= 250].mean()
    return F
d = {'real': [f(p) for p in REAL1], 'made': [f(p) for p in MADE1]}; pickle.dump(d, open('try10.pkl', 'wb'))
