from base import *
import pickle, time
from scipy.signal import fftconvolve
yy, xx = np.mgrid[0:300, 0:300]
def star_kernels(r0, r1):
    n = int(np.ceil(r1)); y, x = np.mgrid[-n:n+1, -n:n+1]; r = np.hypot(y, x); ph = np.arctan2(-y, x)
    w = ((r >= r0) & (r <= r1)).astype(float) / np.maximum(r, 1)   # each distance has the same weight
    return w, w * np.exp(-2j * ph)
def star_map(R, z, out, r0, r1):
    w, k = star_kernels(r0, r1)
    # correlation: sum over q=p+o of z(q) exp(-2 i phi(o)); fftconvolve flips the kernel, phi+pi gives the same second harmonic
    num = fftconvolve(z * out, k, mode='same').real; den = fftconvolve(R * out, w, mode='same'); wo = fftconvolve(out.astype(float), w, mode='same') / w.sum()
    return num / np.maximum(den, 1e-9), wo
def peaks(S, ok, dist, thr):
    mx = ndi.maximum_filter(S, size=2*dist+1)
    p = (S == mx) & ok & (S > thr); return np.argwhere(p)
def feats(a):
    F = {}
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100.0; out = ~m
    R, al, l2 = hessian_ridge(a, 1.5); z = R * np.exp(2j * al)
    ok0 = D > 0.1
    for r0, r1 in ((3, 10), (3, 15), (5, 20), (10, 25), (15, 35)):
        S, wo = star_map(R, z, out, r0, r1); ok = ok0 & (wo > .85); t = f'{r0}_{r1}'
        v = S[ok]; F[f'star_mean_{t}'] = v.mean(); F[f'star_sd_{t}'] = v.std(); F[f'star_p99_{t}'] = np.percentile(v, 99); F[f'star_p01_{t}'] = np.percentile(v, 1); F[f'star_skew_{t}'] = ((v - v.mean())**3).mean() / v.std()**3
        area = ok.sum() / 1e4
        for thr in (.2, .3, .4):
            P = peaks(S, ok, 15, thr); F[f'npk_{t}_{thr}'] = len(P) / area
        P = peaks(S, ok, 15, .1); vals = np.array([S[tuple(q)] for q in P])
        if len(vals) > 5:
            vs = np.sort(vals)[::-1]; F[f'pk_top5_{t}'] = vs[:5].mean(); F[f'pk_top10_{t}'] = vs[:10].mean(); F[f'pk_sd_{t}'] = vals.std()
            # spacing of the ten strongest
            Q = P[np.argsort(-vals)[:10]].astype(float); dd = np.hypot(*(Q[:, None] - Q[None]).transpose(2, 0, 1)); dd[dd == 0] = 1e9; F[f'nn10_{t}'] = dd.min(1).mean() / 100; F[f'nn10cv_{t}'] = dd.min(1).std() / dd.min(1).mean()
            # grey at the peaks against the mean outside
            g = ndi.gaussian_filter(a, 3); F[f'grey_at_pk_{t}'] = np.mean([g[tuple(q)] for q in P[np.argsort(-vals)[:10]]]) / a[ok].mean()
            F[f'D_at_pk_{t}'] = np.mean([D[tuple(q)] for q in P[np.argsort(-vals)[:10]]])
        N = peaks(-S, ok, 15, .1); nv = np.array([-S[tuple(q)] for q in N]); F[f'nneg_{t}'] = (nv > .2).sum() / area
        F[f'neg_top10_{t}'] = np.sort(nv)[::-1][:10].mean() if len(nv) > 9 else np.nan
    # agreement of the direction with distance
    zz = z * ok0; RR = R * ok0
    Z = np.fft.fft2(zz, (600, 600)); W = np.fft.fft2(RR, (600, 600)); cz = np.fft.ifft2(Z * np.conj(Z)); cw = np.fft.ifft2(W * np.conj(W)).real
    oy = np.fft.fftfreq(600, 1/600)[:, None]; ox = np.fft.fftfreq(600, 1/600)[None]; r = np.hypot(oy, ox)
    for e0, e1 in ((4, 6), (6, 9), (9, 13), (13, 18), (18, 25), (25, 35), (35, 50), (50, 70)):
        q = (r >= e0) & (r < e1); F[f'dircorr_{e0}_{e1}'] = cz.real[q].sum() / cw[q].sum()
    # the same, beside the line (offset at right angles) and along: use fourth-order trick: sum over offsets with phase
    # unevenness of line strength: correlation of R with distance
    RRm = (R - R[ok0].mean()) * ok0; M = np.fft.fft2(ok0.astype(float), (600, 600)); cm = np.fft.ifft2(M * np.conj(M)).real; U = np.fft.fft2(RRm, (600, 600)); cu = np.fft.ifft2(U * np.conj(U)).real
    v0 = (RRm**2).sum() / ok0.sum()
    for e0, e1 in ((9, 13), (13, 18), (18, 25), (25, 35), (35, 50), (50, 70), (70, 100)):
        q = (r >= e0) & (r < e1) & (cm > 2000); F[f'ridgecorr_{e0}_{e1}'] = (cu[q].sum() / cm[q].sum()) / v0
    aa = (a - a[ok0].mean()) * ok0; U = np.fft.fft2(aa, (600, 600)); cu = np.fft.ifft2(U * np.conj(U)).real; v0 = (aa**2).sum() / ok0.sum()
    for e0, e1 in ((9, 13), (13, 18), (18, 25), (25, 35), (35, 50), (50, 70), (70, 100)):
        q = (r >= e0) & (r < e1) & (cm > 2000); F[f'greycorr_{e0}_{e1}'] = (cu[q].sum() / cm[q].sum()) / v0
    # gaps: places far from every line; lines = the brightest ridges covering a fixed share, so that the kinds compare alike
    for share in (.15, .25):
        thr = np.quantile(R[ok0], 1 - share); L = (R > thr) & ok0; lab, n = ndi.label(L, np.ones((3, 3))); cnt = np.bincount(lab.ravel()); keep = cnt >= 12; keep[0] = False; L = keep[lab]
        E = ndi.distance_transform_edt(~L) * 10; q = D > .2
        F[f'gap_mean_{share}'] = E[q].mean(); F[f'gap_p95_{share}'] = np.percentile(E[q], 95); F[f'gap_p99_{share}'] = np.percentile(E[q], 99); F[f'gap_gt50_{share}'] = (E[q] > 50).mean(); F[f'gap_gt70_{share}'] = (E[q] > 70).mean()
        g = ndi.gaussian_filter(L * out * 1.0, 15) / np.maximum(ndi.gaussian_filter(out * 1.0, 15), 1e-6); F[f'uneven_lines_{share}'] = g[q].std() / g[q].mean()
        g = ndi.gaussian_filter(L * out * 1.0, 8) / np.maximum(ndi.gaussian_filter(out * 1.0, 8), 1e-6); F[f'uneven8_lines_{share}'] = g[q].std() / g[q].mean()
    return F
if __name__ == '__main__':
    t = time.time(); out = {}
    # test of the star map: a drawn star and a drawn ring
    from skimage.draw import line_aa, circle_perimeter
    s = np.zeros((300, 300))
    for t_ in np.arange(0, 360, 30):
        rr, cc, v = line_aa(150 - int(5*np.sin(np.deg2rad(t_))), 100 + int(5*np.cos(np.deg2rad(t_))), 150 - int(30*np.sin(np.deg2rad(t_))), 100 + int(30*np.cos(np.deg2rad(t_)))); s[rr, cc] = np.maximum(s[rr, cc], v * 200)
    for rad in (8, 14, 20, 26):
        rr, cc = circle_perimeter(150, 200, rad); s[rr, cc] = 200
    s = ndi.gaussian_filter(s, 1); R, al, _ = hessian_ridge(s, 1.5); S, wo = star_map(R, R*np.exp(2j*al), np.ones((300, 300), bool), 3, 25); print('star', S[150, 100].round(2), 'rings', S[150, 200].round(2))
    for nm, L in (('real', REAL1), ('made', MADE1)): out[nm] = [feats(load(p)) for p in L]
    pickle.dump(out, open('bat2.pkl', 'wb')); print('s', time.time() - t)
