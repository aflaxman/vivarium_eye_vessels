from base import *
import pickle, time
yy, xx = np.mgrid[0:300, 0:300]
def feats(a):
    F = {}
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; out = D > .15
    R, al, l2 = hessian_ridge(a, 1.5); z = R * np.exp(2j * al)
    # border pixels
    F['bord_left'] = a[:, 0].mean() / a[:, 1:4].mean(); F['bord_right'] = a[:, -1].mean() / a[:, -4:-1].mean(); F['bord_top'] = a[0].mean() / a[1:4].mean(); F['bord_bot'] = a[-1].mean() / a[-4:-1].mean()
    F['bord_lr'] = (F['bord_left'] + F['bord_right']) / 2; F['bord_tb'] = (F['bord_top'] + F['bord_bot']) / 2; F['bord_all'] = (F['bord_lr'] + F['bord_tb']) / 2
    # outwards
    r_ = lambda e0, e1, q=R: q[(D > e0) & (D <= e1)].mean()
    F['out_ridge_.2-.5/.9+'] = r_(.2, .5) / r_(.9, 9); F['out_ridge_.05-.6/.9+'] = r_(.05, .6) / r_(.9, 9); F['out_ridge_.05-.4/.7+'] = r_(.05, .4) / r_(.7, 9); F['out_grey_.05-.6/.9+'] = r_(.05, .6, a) / r_(.9, 9, a); F['out_ridge_.4-.7/1+'] = r_(.4, .7) / r_(1.0, 9)
    for s in (1.0, 2.0, 3.0):
        Q, _, _ = hessian_ridge(a, s); F[f'out_ridge_.05-.6/.9+_s{s}'] = r_(.05, .6, Q) / r_(.9, 9, Q); F[f'out_ridge_.05-.6/.6+_s{s}'] = r_(.05, .6, Q) / r_(.6, 9, Q)
    bl = (a < 1) * 1.0; F['out_black_.05-.6/.9+'] = r_(.05, .6, bl) / r_(.9, 9, bl)
    sq = a**2; cf = lambda e0, e1: np.sqrt(r_(e0, e1, sq) - r_(e0, e1, a)**2) / r_(e0, e1, a); F['out_contrast_.05-.6/.9+'] = cf(.05, .6) / cf(.9, 9)
    # corners: beyond 1.75 mm from the centre of the picture, against sides
    d0 = np.hypot(yy - 149.5, xx - 149.5) / 100; c = d0 > 1.65; F['corner_ridge'] = R[c].mean() / R[out & ~c].mean(); F['corner_grey'] = a[c].mean() / a[out & ~c].mean()
    lr = (np.abs(yy - 149.5) < 60) & (np.abs(xx - 149.5) > 100) & out; tb = (np.abs(xx - 149.5) < 60) & (np.abs(yy - 149.5) > 100) & out
    F['ridge_lr/tb'] = R[lr].mean() / R[tb].mean(); F['grey_lr/tb'] = a[lr].mean() / a[tb].mean(); F['ridge_lr/corner'] = R[lr].mean() / R[c].mean(); F['ridge_tb/corner'] = R[tb].mean() / R[c].mean()
    # dull places
    for s in (5, 8, 12, 20):
        w = np.maximum(ndi.gaussian_filter(out * 1.0, s, mode='constant'), 1e-6); g = ndi.gaussian_filter(a * out, s, mode='constant') / w; v = ndi.gaussian_filter(sq * out, s, mode='constant') / w; con = np.sqrt(np.maximum(v - g * g, 0)) / np.maximum(g, 1); rr = ndi.gaussian_filter(R * out, s, mode='constant') / w; b = ndi.gaussian_filter(bl * out, s, mode='constant') / w
        ok = out & (w > .5)
        for nm, q in (('con', con), ('ridge', rr), ('grey', g), ('rg', rr / np.maximum(g, 1)), ('black', b)):
            md = np.median(q[ok]); q5, q95 = np.percentile(q[ok], [2, 98]) / md
            F[f'{nm}_lo_{s}'] = q5; F[f'{nm}_hi_{s}'] = q95; F[f'{nm}_sd_{s}'] = q[ok].std() / md; F[f'{nm}_skew_{s}'] = ((q[ok] - q[ok].mean())**3).mean() / q[ok].std()**3
        F[f'dull_{s}'] = (con[ok] < .85 * np.median(con[ok])).mean(); F[f'dull8_{s}'] = (con[ok] < .8 * np.median(con[ok])).mean()
    # direction by strength and scale
    for s in (1.0, 1.5, 2.5, 4.0):
        Q, A, _ = hessian_ridge(a, s); zz = Q * np.exp(2j * A)
        F[f'dirx_out_s{s}'] = (zz[out].sum() / Q[out].sum()).real; F[f'dirx_in_s{s}'] = (zz[m].sum() / Q[m].sum()).real
        q1, q2, q3 = np.quantile(Q[out], [.5, .8, .93])
        for nm, sel in (('weak', Q < q1), ('mid', (Q >= q1) & (Q < q2)), ('strong', (Q >= q2) & (Q < q3)), ('top', Q >= q3)):
            e = out & sel; F[f'dirx_{nm}_s{s}'] = np.cos(2 * A[e]).mean()
    # share of energy by direction of the wave vector, wavelengths 60-200 um, outside (masked, mean taken off)
    b0 = (a - a[out].mean()) * ndi.gaussian_filter(out * 1.0, 4); P = np.abs(np.fft.fft2(b0))**2; fy = np.fft.fftfreq(300)[:, None]; fx = np.fft.fftfreq(300)[None]; f = np.hypot(fy, fx); th = np.abs(np.rad2deg(np.arctan2(np.abs(fy), np.abs(fx) + 1e-12)))
    for l0, l1 in ((25, 40), (40, 60), (60, 100), (100, 200), (200, 500)):
        q = (f > 10 / l1) & (f <= 10 / l0); px, py = P[q & (th < 30)].mean(), P[q & (th > 60)].mean(); F[f'power_x/y_{l0}_{l1}'] = np.log(px / py)
    tot = P[f > 10/1000].sum()
    for l0, l1 in ((25, 40), (40, 60), (60, 100), (100, 200), (200, 500), (500, 1000)):
        q = (f > 10 / l1) & (f <= 10 / l0); F[f'power_{l0}_{l1}'] = P[q].sum() / tot
    return F
if __name__ == '__main__':
    import sys
    k = int(sys.argv[1]); n = 2; t = time.time(); L = [('real', i, p) for i, p in enumerate(REAL1)] + [('made', i, p) for i, p in enumerate(MADE1)]
    pickle.dump([(nm, i, feats(load(p))) for j, (nm, i, p) in enumerate(L) if j % n == k], open(f'bat3_{k}.pkl', 'wb')); print(k, time.time() - t)
