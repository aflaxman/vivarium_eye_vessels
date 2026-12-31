from base import *
import pickle, time
yy, xx = np.mgrid[0:300, 0:300]
def feats(a, up):
    F = {}
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; out = ~m; p = measure.regionprops(m.astype(int))[0]; cy, cx = p.centroid
    R, al, l2 = hessian_ridge(a, 1.5); an = np.rad2deg(np.arctan2(-(yy - cy), xx - cx)) % 360
    side = lambda c0, h=45: np.abs((an - c0 + 180) % 360 - 180) <= h
    q = lambda z: R[z].mean() / a[z].mean()
    # the same distance from the outline, by side
    ring = (D > .4) & (D < .9); v = [q(ring & side(c)) for c in (0, 90, 180, 270)]; w = [q(ring & side(c, 22)) for c in (45, 135, 225, 315)]
    F['C_tb/lr_same_D'] = (v[1] + v[3]) / (v[0] + v[2]); F['C_t/b'] = v[1] / v[3]; F['C_l/r'] = v[2] / v[0]; F['C_sides_spread'] = np.std(v) / np.mean(v); F['C_diag/axes_same_D'] = np.mean(w) / np.mean(v)
    v = [R[ring & side(c)].mean() for c in (0, 90, 180, 270)]; F['R_tb/lr_same_D'] = (v[1] + v[3]) / (v[0] + v[2]); F['R_sides_spread'] = np.std(v) / np.mean(v)
    v = [a[ring & side(c)].mean() for c in (0, 90, 180, 270)]; F['a_tb/lr_same_D'] = (v[1] + v[3]) / (v[0] + v[2]); F['a_sides_spread'] = np.std(v) / np.mean(v)
    # near/far crispness by side
    for c, nm in ((0, 'r'), (90, 't'), (180, 'l'), (270, 'b')): F[f'K_{nm}'] = q((D > .05) & (D <= .3) & side(c)) / q(D > .5)
    # near/far by plain distance from the centre of the dark middle (no outline needed): the ellipse of the middle, scaled
    A, B, t = p.major_axis_length / 2, p.minor_axis_length / 2, p.orientation
    rr = np.hypot(yy - cy, xx - cx) / 100; req = np.sqrt(m.sum() / np.pi) / 100
    F['K_circle'] = q((rr > req + .1) & (rr < req + .4)) / q(rr > req + .6)
    F['K_circle_abs'] = q((rr > .8) & (rr < 1.0)) / q(rr > 1.4)
    # slopes across the picture of crispness, grey, line strength, beyond 0.3 mm
    o = D > .3; s = 10; w_ = np.maximum(ndi.gaussian_filter(out * 1.0, s, mode='constant'), 1e-6); g = ndi.gaussian_filter(a * out, s, mode='constant') / w_; r_ = ndi.gaussian_filter(R * out, s, mode='constant') / w_; C = r_ / np.maximum(g, 1)
    X = np.c_[np.ones(o.sum()), (xx[o] - 149.5) / 100, (yy[o] - 149.5) / 100, D[o]]
    for nm, Q in (('C', C), ('g', g), ('r', r_)):
        c = np.linalg.lstsq(X, Q[o], rcond=None)[0]; F[f'{nm}_sx'] = abs(c[1]) / Q[o].mean(); F[f'{nm}_sy'] = abs(c[2]) / Q[o].mean(); F[f'{nm}_slope'] = np.hypot(c[1], c[2]) / Q[o].mean(); F[f'{nm}_sD'] = c[3] / Q[o].mean()
        res = Q[o] - X @ c; F[f'{nm}_rest'] = res.std() / Q[o].mean()
    # dull places: crispness under 0.85 of the median, share of the area beyond 0.3 mm; where
    md = np.median(C[o]); dl = o & (C < .87 * md); F['dull_share'] = dl.sum() / o.sum(); br = o & (C > 1.13 * md); F['crisp_share'] = br.sum() / o.sum(); F['dull_far'] = (dl & (D > .7)).sum() / (o & (D > .7)).sum()
    F['dull_tb_edge'] = (dl & ((yy < 50) | (yy >= 250))).sum() / (o & ((yy < 50) | (yy >= 250))).sum()
    lab, n = ndi.label(dl); sz = np.bincount(lab.ravel())[1:] if n else np.array([0]); F['dull_largest_mm2'] = sz.max() / 1e4
    # wide vessels of the upper layer: top hat of its smoothing
    ub = ndi.gaussian_filter(up, 3); th = ub - ndi.gaussian_filter(up, 12); e = o & (th > np.quantile(th[o], .97)); far_ = o & (ndi.distance_transform_edt(~e) > 12)
    Cs = ndi.gaussian_filter(R, 3) / np.maximum(ndi.gaussian_filter(a, 3), 1)
    F['under_wide_C'] = (R[e].mean() / a[e].mean()) / (R[far_].mean() / a[far_].mean()); F['under_wide_R'] = R[e].mean() / R[far_].mean(); F['under_wide_g'] = a[e].mean() / a[far_].mean(); F['under_wide_black'] = (a[e] < 1).mean() / (a[far_] < 1).mean(); F['under_wide_sd'] = a[e].std() / a[far_].std()
    # rim
    F['rim_rows'] = a[[0, 299]].mean() / a[[1, 2, 3, 296, 297, 298]].mean(); F['rim_cols'] = a[:, [0, 299]].mean() / a[:, [1, 2, 3, 296, 297, 298]].mean(); F['rim2_rows'] = a[[1, 298]].mean() / a[[2, 3, 4, 295, 296, 297]].mean()
    F['rim_rows_up'] = up[[0, 299]].mean() / up[[1, 2, 3, 296, 297, 298]].mean(); F['rim_cols_up'] = up[:, [0, 299]].mean() / up[:, [1, 2, 3, 296, 297, 298]].mean()
    F['rim_rows_sd'] = a[[0, 299]].std() / a[[1, 2, 3, 296, 297, 298]].std(); F['rim_cols_sd'] = a[:, [0, 299]].std() / a[:, [1, 2, 3, 296, 297, 298]].std()
    return F
if __name__ == '__main__':
    t = time.time(); L = [('real', i, p) for i, p in enumerate(REAL1)] + [('made', i, p) for i, p in enumerate(MADE1)]
    pickle.dump([(nm, i, feats(load(p), load(p.replace('_deep', '_upper')))) for j, (nm, i, p) in enumerate(L)], open('bat6_0.pkl', 'wb')); print(time.time() - t)
