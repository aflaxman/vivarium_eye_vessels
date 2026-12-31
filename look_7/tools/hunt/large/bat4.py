from base import *
import pickle, time
yy, xx = np.mgrid[0:300, 0:300]
def binfit(q, by, w):
    """best function of `by` (bins), weights 1"""
    n = np.bincount(by, minlength=w); s = np.bincount(by, q, minlength=w); return (s / np.maximum(n, 1))[by]
def feats(a):
    F = {}
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; out = D > .15
    R, al, l2 = hessian_ridge(a, 1.5)
    for s in (8, 12, 20):
        w = np.maximum(ndi.gaussian_filter(out * 1.0, s, mode='constant'), 1e-6); g = ndi.gaussian_filter(a * out, s, mode='constant') / w; rr = ndi.gaussian_filter(R * out, s, mode='constant') / w
        ok = out & (w > .5); C = (rr / np.maximum(g, 1))[ok]; C = C / C.mean(); G = g[ok] / g[ok].mean(); Q = rr[ok] / rr[ok].mean()
        d, y, x = D[ok], yy[ok], xx[ok]
        t0 = C.var(); F[f'C_sd_{s}'] = np.sqrt(t0)
        fd = binfit(C, np.minimum((d * 10).astype(int), 12), 13); F[f'C_sd_byD_{s}'] = np.sqrt(np.var(fd)); F[f'C_sd_restD_{s}'] = np.sqrt(np.var(C - fd))
        r1 = C - fd; fy = binfit(r1, y // 10, 30); F[f'C_sd_byrow_{s}'] = fy.std(); r2 = r1 - fy; fx = binfit(r2, x // 10, 30); F[f'C_sd_bycol_{s}'] = fx.std(); r3 = r2 - fx; F[f'C_sd_rest_{s}'] = r3.std(); F[f'C_rest_skew_{s}'] = (r3**3).mean() / r3.std()**3
        F[f'C_rest_p2_{s}'] = np.percentile(r3, 2); F[f'C_rest_p98_{s}'] = np.percentile(r3, 98)
        F[f'corr_C_G_{s}'] = np.corrcoef(C, G)[0, 1]; F[f'corr_Q_G_{s}'] = np.corrcoef(Q, G)[0, 1]; F[f'G_sd_{s}'] = G.std(); F[f'Q_sd_{s}'] = Q.std()
        fdg = binfit(G, np.minimum((d * 10).astype(int), 12), 13); F[f'G_sd_restD_{s}'] = (G - fdg).std()
        fdq = binfit(Q, np.minimum((d * 10).astype(int), 12), 13); F[f'Q_sd_byD_{s}'] = fdq.std(); F[f'Q_sd_restD_{s}'] = (Q - fdq).std()
    # strength and length of lines by direction (bins of 30 degrees about 0, 30, .. 150)
    sk, R2, al2 = lines(a, 1.5, t=12.0); e = sk & out; an = np.rad2deg(al2[e]) % 180; st = R2[e]; tot = out.sum() / 1e4
    for c0 in (0, 30, 60, 90, 120, 150):
        dd = np.abs((an - c0 + 90) % 180 - 90) <= 15; F[f'len_{c0}'] = dd.mean(); F[f'str_{c0}'] = st[dd].mean() / st.mean()
    F['len_hv'] = np.log(F['len_0'] / F['len_90']); F['str_hv'] = np.log(F['str_0'] / F['str_90']); F['len_tot'] = e.sum() / 100 / tot
    # the outermost row and column: spread and likeness to the next
    F['rim_sd_tb'] = (a[0].std() + a[-1].std()) / (a[1:4].std() + a[-4:-1].std()); F['rim_cc_tb'] = (np.corrcoef(a[0], a[1])[0, 1] + np.corrcoef(a[-1], a[-2])[0, 1]) / 2 - (np.corrcoef(a[1], a[2])[0, 1] + np.corrcoef(a[-2], a[-3])[0, 1]) / 2
    F['rim_black_tb'] = ((a[0] < 1).mean() + (a[-1] < 1).mean()) / ((a[1:4] < 1).mean() + (a[-4:-1] < 1).mean() + 1e-3)
    F['rim_black_lr'] = ((a[:, 0] < 1).mean() + (a[:, -1] < 1).mean()) / ((a[:, 1:4] < 1).mean() + (a[:, -4:-1] < 1).mean() + 1e-3)
    return F
if __name__ == '__main__':
    import sys
    k = int(sys.argv[1]); n = 2; t = time.time(); L = [('real', i, p) for i, p in enumerate(REAL1)] + [('made', i, p) for i, p in enumerate(MADE1)]
    pickle.dump([(nm, i, feats(load(p))) for j, (nm, i, p) in enumerate(L) if j % n == k], open(f'bat4_{k}.pkl', 'wb')); print(k, time.time() - t)
