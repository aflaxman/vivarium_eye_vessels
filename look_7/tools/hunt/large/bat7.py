from bat2 import *
def feats(a):
    F = {}
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100.0; out = ~m; ok0 = D > .1
    R, al, l2 = hessian_ridge(a, 1.5); z = R * np.exp(2j * al)
    sk = lines(a, 1.5, t=12.)[0]; zb = sk * np.exp(2j * al)
    for nm, Rq, zq in (('g', R, z), ('b', sk * 1.0, zb), ('p', np.sqrt(R), np.sqrt(R) * np.exp(2j * al))):
        for r0, r1 in ((3, 9), (3, 12), (3, 15), (5, 12), (5, 16), (8, 16), (5, 20), (10, 20)):
            S, wo = star_map(Rq, zq, out, r0, r1); ok = ok0 & (wo > .85); area = ok.sum() / 1e4
            for sg, tn in ((-1, 'ring'), (1, 'star')):
                P = peaks(sg * S, ok, 12, .05); v = np.sort([sg * S[tuple(q)] for q in P])[::-1]
                for n in (5, 10, 20): F[f'{nm}_{tn}_top{n}_{r0}_{r1}'] = v[:n].mean()
                F[f'{nm}_{tn}_sd_{r0}_{r1}'] = S[ok].std()
    # core of the dark middle
    cy, cx = ndi.center_of_mass(m); yy, xx = np.mgrid[0:300, 0:300]; rr = np.hypot(yy - cy, xx - cx); Di = ndi.distance_transform_edt(m)
    o = D > .1
    for nm, q in (('c20', rr < 20), ('c30', rr < 30), ('d30', Di > 30), ('d25', Di > 25), ('d40', Di > 40), ('ring10_20', (Di > 10) & (Di <= 20))):
        if q.sum() < 100: continue
        v = a[q]; F[f'core_black_{nm}'] = (v < 1).mean(); F[f'core_grey_{nm}'] = v.mean() / a[o].mean(); F[f'core_greyabs_{nm}'] = v.mean(); F[f'core_sd_{nm}'] = v.std() / v.mean(); F[f'core_p90_{nm}'] = np.percentile(v, 90) / v.mean(); F[f'core_med_{nm}'] = np.median(v)
    F['core/ring_black'] = F['core_black_c30'] / F['core_black_ring10_20']; F['core/ring_grey'] = F['core_grey_c30'] / F['core_grey_ring10_20']
    return F
if __name__ == '__main__':
    import sys
    k = int(sys.argv[1]); n = 2; t = time.time(); L = [('real', i, p) for i, p in enumerate(REAL1)] + [('made', i, p) for i, p in enumerate(MADE1)]
    pickle.dump([(nm, i, feats(load(p))) for j, (nm, i, p) in enumerate(L) if j % n == k], open(f'bat7_{k}.pkl', 'wb')); print(k, time.time() - t)
