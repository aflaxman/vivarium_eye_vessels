from base import *
import pickle, time
yy, xx = np.mgrid[0:300, 0:300]
def ring_cover(R, al, thr, radii, K=24, tol=25, sign=1):
    """for every place and radius: the share of the circle about it that is covered by a bright line running along the circle (sign 1) or pointing at its middle (sign -1)"""
    B = []
    for k in range(K):
        ph = 2 * np.pi * k / K; want = ph + np.pi / 2 if sign == 1 else ph   # direction along the circle at the angle ph, up positive
        d = np.abs((al - want + np.pi / 2) % np.pi - np.pi / 2); b = (R > thr) & (d < np.deg2rad(tol)); B.append(ndi.maximum_filter(b, size=3).astype(np.float32))
    out = []
    for r in radii:
        c = np.zeros(R.shape, np.float32)
        for k in range(K):
            ph = 2 * np.pi * k / K; dy, dx = -int(round(r * np.sin(ph))), int(round(r * np.cos(ph)))
            c += ndi.shift(B[k], (-dy, -dx), order=0, mode='constant', prefilter=False) if False else roll0(B[k], -dy, -dx)
        out.append(c / K)
    return np.array(out)
def roll0(b, sy, sx):
    o = np.zeros_like(b); h, w = b.shape
    ys, yd = (slice(max(0, -sy), min(h, h - sy)), slice(max(0, sy), min(h, h + sy))); xs, xd = (slice(max(0, -sx), min(w, w - sx)), slice(max(0, sx), min(w, w + sx)))
    o[yd, xd] = b[ys, xs]; return o
def count(M, ok, thr, dist):
    mx = ndi.maximum_filter(M, size=2 * dist + 1); p = (M == mx) & ok & (M >= thr); lab, n = ndi.label(p, np.ones((3, 3))); return n
def feats(a, up=None):
    F = {}
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; out = ~m
    R, al, l2 = hessian_ridge(a, 1.5); z = R * np.exp(2j * al)
    K = lambda s0, s1, Q=R: Q[(D > s0) & (D <= s1)].mean() / a[(D > s0) & (D <= s1)].mean()
    for n0, n1 in ((.05, .2), (.08, .3), (.1, .3), (.1, .25), (.05, .3)):
        for f0 in (.5, .6, .7): F[f'K_{n0}_{n1}/{f0}'] = K(n0, n1) / K(f0, 9)
    for s in (1.0, 2.0, 2.5): Q = hessian_ridge(a, s)[0]; F[f'K_.1_.3/.6_s{s}'] = K(.1, .3, Q) / K(.6, 9, Q)
    # ground: grey farther than 25 um from every line, near and far
    sk = lines(a, 1.5, t=12.)[0]; near = ndi.distance_transform_edt(~sk); gr = near > 2.5
    G = lambda s0, s1: a[(D > s0) & (D <= s1) & gr].mean()
    F['ground_.05_.3/.6'] = G(.05, .3) / G(.6, 9); F['ground_.05_.3/mean'] = G(.05, .3) / a[D > .3].mean(); F['ground_.6/mean'] = G(.6, 9) / a[D > .3].mean(); F['ground_mean'] = a[(D > .1) & gr].mean() / a[D > .1].mean()
    # strips
    st = np.zeros((300, 300), int); st[:40] = 1; st[-40:] = 1; e = (st == 0) & ((xx < 40) | (xx >= 260)); st[e] = 2
    q = lambda k, o=(D > .15): R[(st == k) & o].mean() / a[(st == k) & o].mean(); F['crisp_tb/lr'] = q(1) / q(2)
    # direction with equal weight of the four sides
    cy, cx = ndi.center_of_mass(m); an = np.rad2deg(np.arctan2(-(yy - cy), xx - cx)) % 360; o = D > .1
    for nm, Q, A in (('s1.5', R, al), ('s2.5',) + hessian_ridge(a, 2.5)[:2]):
        zz = Q * np.exp(2j * A); v = []
        for c0 in (0, 90, 180, 270):
            u = o & (np.abs((an - c0 + 180) % 360 - 180) <= 45); v.append((zz[u].sum() / Q[u].sum()).real)
        F[f'dirx4_{nm}'] = np.mean(v); F[f'dirx_lr_{nm}'] = (v[0] + v[2]) / 2; F[f'dirx_tb_{nm}'] = (v[1] + v[3]) / 2; F[f'dir_around_{nm}'] = (F[f'dirx_tb_{nm}'] - F[f'dirx_lr_{nm}']) / 2
    for k in (1, 2, 3, 5, 8):
        dx = np.abs(a[:, k:] - a[:, :-k])[(D[:, k:] > .1) & (D[:, :-k] > .1)].mean(); dy = np.abs(a[k:] - a[:-k])[(D[k:] > .1) & (D[:-k] > .1)].mean(); F[f'diff_x/y_{k}'] = dx / dy
        i = m; dx = np.abs(a[:, k:] - a[:, :-k])[i[:, k:] & i[:, :-k]].mean(); dy = np.abs(a[k:] - a[:-k])[i[k:] & i[:-k]].mean(); F[f'diffin_x/y_{k}'] = dx / dy
    # rings and spokes
    thr = np.quantile(R[D > .1], .7); radii = np.arange(4, 17); ok = (D > .1) & (yy > 14) & (yy < 285) & (xx > 14) & (xx < 285); area = ok.sum() / 1e4
    for sg, nm in ((1, 'ring'), (-1, 'spoke')):
        C = ring_cover(R, al, thr, radii, sign=sg)
        for r0, r1 in ((4, 7), (7, 11), (11, 16)):
            M = C[(radii >= r0) & (radii <= r1)].max(0); v = M[ok]; F[f'{nm}_mean_{r0}_{r1}'] = v.mean(); F[f'{nm}_p99_{r0}_{r1}'] = np.percentile(v, 99); F[f'{nm}_p999_{r0}_{r1}'] = np.percentile(v, 99.8)
            for t in ((.6, .7, .8) if r0 < 7 else (.5, .6, .7)): F[f'{nm}_n{t}_{r0}_{r1}'] = count(M, ok, t, 8) / area
    if up is not None:
        # does the crispness fall under wide bright vessels of the upper layer?
        s = 6; w = np.maximum(ndi.gaussian_filter(out * 1.0, s, mode='constant'), 1e-6); C = ndi.gaussian_filter(R * out, s, mode='constant') / np.maximum(ndi.gaussian_filter(a * out, s, mode='constant'), 1e-3)
        o = (D > .3); ub = ndi.gaussian_filter(up, 4); F['up_corr_crisp'] = np.corrcoef(ub[o], C[o])[0, 1]; gd = ndi.gaussian_filter(a, 4); F['up_corr_grey'] = np.corrcoef(ub[o], gd[o])[0, 1]
        wide = ub > np.quantile(ub[o], .95); F['crisp_under_wide'] = C[o & wide].mean() / C[o].mean(); F['grey_under_wide'] = gd[o & wide].mean() / gd[o].mean(); Rs = ndi.gaussian_filter(R, 4); F['ridge_under_wide'] = Rs[o & wide].mean() / Rs[o].mean()
    return F
if __name__ == '__main__':
    import sys
    # test: a drawn ring, a drawn square star
    from skimage.draw import circle_perimeter
    k = int(sys.argv[1]); n = 3
    if k == 0:
        s = np.zeros((300, 300)); rr, cc = circle_perimeter(120, 80, 9); s[rr, cc] = 200; s = ndi.gaussian_filter(s, 1); R, al, _ = hessian_ridge(s, 1.5); C = ring_cover(R, al, 5, range(4, 17)); print('ring of 9 px: cover by radius at its middle', C[:, 120, 80].round(2)); C = ring_cover(R, al, 5, range(4, 17), sign=-1); print('as spokes', C[:, 120, 80].round(2))
    t = time.time(); L = [('real', i, p) for i, p in enumerate(REAL1)] + [('made', i, p) for i, p in enumerate(MADE1)]
    pickle.dump([(nm, i, feats(load(p), load(p.replace('_deep', '_upper')))) for j, (nm, i, p) in enumerate(L) if j % n == k], open(f'bat5_{k}.pkl', 'wb')); print(k, time.time() - t)
