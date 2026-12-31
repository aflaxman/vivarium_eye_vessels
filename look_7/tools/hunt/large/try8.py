from base import *
yy, xx = np.mgrid[0:300, 0:300]
def f(a):
    F = {}
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; cy, cx = ndi.center_of_mass(m); R, al, l2 = hessian_ridge(a, 1.5); an = np.rad2deg(np.arctan2(-(yy - cy), xx - cx)) % 360
    side = lambda c0: np.abs((an - c0 + 180) % 360 - 180) <= 45
    lr, tb = side(0) | side(180), side(90) | side(270); q = lambda z: R[z].mean() / a[z].mean()
    F['near_lr/far_tb'] = q(lr & (D > .05) & (D <= .5)) / q(tb & (D > .5)); F['near_lr/far_tb_b'] = q(lr & (D > .05) & (D <= .4)) / q(tb & (D > .6)); F['near_lr/far_t'] = q(lr & (D > .05) & (D <= .5)) / q(side(90) & (D > .5))
    F['tb/lr .3-.9'] = q(tb & (D > .3) & (D < .9)) / q(lr & (D > .3) & (D < .9)); F['tb/lr .4-1'] = q(tb & (D > .4) & (D < 1.)) / q(lr & (D > .4) & (D < 1.)); F['tb/lr .4-.8'] = q(tb & (D > .4) & (D < .8)) / q(lr & (D > .4) & (D < .8)); F['tb/lr .05-.9'] = q(tb & (D > .05) & (D < .9)) / q(lr & (D > .05) & (D < .9))
    # the outline
    cn = measure.find_contours(ndi.gaussian_filter(m.astype(float), 1.0), .5); cn = max(cn, key=len); per = np.hypot(*np.diff(cn, axis=0).T).sum(); F['ragged'] = per / (2 * np.sqrt(np.pi * m.sum()))
    for s in (8, 12):
        m2, _, _ = middle(a, s); cn = measure.find_contours(ndi.gaussian_filter(m2.astype(float), 1.0), .5); cn = max(cn, key=len); per = np.hypot(*np.diff(cn, axis=0).T).sum(); F[f'ragged_{s}'] = per / (2 * np.sqrt(np.pi * m2.sum())); F[f'area_{s}'] = m2.sum() / 1e4; F[f'solid_{s}'] = measure.regionprops(m2.astype(int))[0].solidity
        b = measure.regionprops(m2.astype(int))[0]; F[f'w_h_{s}'] = (b.bbox[3] - b.bbox[1]) / (b.bbox[2] - b.bbox[0]); F[f'offx_{s}'] = (b.centroid[1] - 149.5) / 100; F[f'offy_{s}'] = (b.centroid[0] - 149.5) / 100
    # dull places at other settings
    out = ~m; o = D > .3
    for s in (8, 10, 14):
        w_ = np.maximum(ndi.gaussian_filter(out * 1.0, s, mode='constant'), 1e-6); C = ndi.gaussian_filter(R * out, s, mode='constant') / np.maximum(ndi.gaussian_filter(a * out, s, mode='constant'), 1e-3); md = np.median(C[o])
        for t in (.83, .87, .91):
            for w in (40, 60): e = (yy < w) | (yy >= 300 - w); F[f'dull_s{s}_t{t}_w{w}'] = (C[e] < t * md).mean()
            e = ((xx < 50) | (xx >= 250)) & (yy >= 50) & (yy < 250); F[f'dull_side_s{s}_t{t}'] = (C[e & o] < t * md).mean()
    # sectors for the direction
    v = R[D > .1]; F['dummy'] = 0
    return F
import pickle
d = {'real': [f(load(p)) for p in REAL1], 'made': [f(load(p)) for p in MADE1]}; pickle.dump(d, open('try8.pkl', 'wb'))
