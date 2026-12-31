from base import *
import pickle, time
yy, xx = np.mgrid[0:300, 0:300]
def feats(a):
    F = {}
    m, lo, hi = middle(a)
    p = measure.regionprops(m.astype(int))[0]
    F['mid_area_mm2'] = m.sum() / 1e4
    b = p.bbox; F['mid_w'] = (b[3]-b[1]) / 100; F['mid_h'] = (b[2]-b[0]) / 100; F['mid_w_h'] = F['mid_w'] / F['mid_h']
    F['mid_solidity'] = p.solidity; F['mid_ecc'] = p.eccentricity
    cn = measure.find_contours(ndi.gaussian_filter(m.astype(float), 1.0), .5); cn = max(cn, key=len)
    per = np.hypot(*np.diff(cn, axis=0).T).sum(); F['mid_circ'] = 4*np.pi*m.sum()/per**2
    cy, cx = p.centroid
    # ellipse of the same second moments
    yy0, xx0 = yy - cy, xx - cx
    F['mid_offx'] = (cx - 149.5) / 100; F['mid_offy'] = (cy - 149.5) / 100
    D = ndi.distance_transform_edt(~m) / 100.0  # mm from the outline
    Din = ndi.distance_transform_edt(m) / 100.0
    R, al, l2 = hessian_ridge(a, 1.5)
    far = D > 0.5
    base = a[far].mean(); Rb = R[far].mean()
    edges = [0, .05, .1, .15, .2, .3, .4, .5, .7, .9, 1.2]
    for e0, e1 in zip(edges[:-1], edges[1:]):
        z = (D > e0) & (D <= e1)
        F[f'grey_at_{e0}_{e1}'] = a[z].mean() / base if z.sum() > 200 else np.nan
        F[f'ridge_at_{e0}_{e1}'] = R[z].mean() / Rb if z.sum() > 200 else np.nan
    F['grey_in'] = a[Din > .1].mean() / base
    # large-scale unevenness outside: cell means at several sizes, only cells wholly beyond 0.3 mm
    out = D > 0.3
    for s in (5, 10, 20, 30):   # sigma in px
        w = ndi.gaussian_filter(out.astype(float), s, mode='constant'); g = ndi.gaussian_filter(a * out, s, mode='constant') / np.maximum(w, 1e-6)
        ok = out & (w > 0.4); F[f'uneven_grey_{s}'] = g[ok].std() / g[ok].mean()
        g2 = ndi.gaussian_filter(R * out, s, mode='constant') / np.maximum(w, 1e-6); F[f'uneven_ridge_{s}'] = g2[ok].std() / g2[ok].mean()
        v = ndi.gaussian_filter((a**2) * out, s, mode='constant') / np.maximum(w, 1e-6); c = np.sqrt(np.maximum(v - g**2, 0)) / g
        F[f'contrast_mean_{s}'] = c[ok].mean(); F[f'uneven_contrast_{s}'] = c[ok].std() / c[ok].mean()
        F[f'grey_contrast_corr_{s}'] = np.corrcoef(g[ok], c[ok])[0, 1]
        # extremes
        F[f'grey_low_{s}'] = np.percentile(g[ok], 2) / g[ok].mean(); F[f'grey_high_{s}'] = np.percentile(g[ok], 98) / g[ok].mean()
    # plane fit outside
    A = np.c_[np.ones(out.sum()), (xx[out] - 149.5) / 100, (yy[out] - 149.5) / 100]
    for nm, q in (('grey', a), ('ridge', R)):
        c = np.linalg.lstsq(A, q[out], rcond=None)[0]; F[nm + '_slope_x'] = c[1] / c[0]; F[nm + '_slope_y'] = c[2] / c[0]; F[nm + '_slope'] = np.hypot(c[1], c[2]) / c[0]
    # corners against middles of the sides
    k = 60
    cor = np.mean([a[:k, :k].mean(), a[:k, -k:].mean(), a[-k:, :k].mean(), a[-k:, -k:].mean()])
    sid = np.mean([a[:k, 120:180].mean(), a[-k:, 120:180].mean(), a[120:180, :k].mean(), a[120:180, -k:].mean()])
    F['corner_side_grey'] = cor / sid
    corR = np.mean([R[:k, :k].mean(), R[:k, -k:].mean(), R[-k:, :k].mean(), R[-k:, -k:].mean()]); sidR = np.mean([R[:k, 120:180].mean(), R[-k:, 120:180].mean(), R[120:180, :k].mean(), R[120:180, -k:].mean()])
    F['corner_side_ridge'] = corR / sidR
    F['corner_spread'] = np.std([a[:k, :k].mean(), a[:k, -k:].mean(), a[-k:, :k].mean(), a[-k:, -k:].mean()]) / cor
    F['top_bottom'] = a[:50].mean() / a[-50:].mean(); F['left_right'] = a[:, :50].mean() / a[:, -50:].mean()
    F['topbot_leftright'] = (a[:50].mean() + a[-50:].mean()) / (a[:, :50].mean() + a[:, -50:].mean())
    F['ridge_topbot_leftright'] = (R[:50].mean() + R[-50:].mean()) / (R[:, :50].mean() + R[:, -50:].mean())
    # borders
    for w_ in (1, 2, 4, 8):
        fr = np.zeros_like(m); fr[:w_] = fr[-w_:] = True; fc = np.zeros_like(m); fc[:, :w_] = fc[:, -w_:] = True
        inn = far.copy(); inn[:20] = inn[-20:] = False; inn[:, :20] = inn[:, -20:] = False
        F[f'border_rows_{w_}'] = a[fr].mean() / a[inn].mean(); F[f'border_cols_{w_}'] = a[fc].mean() / a[inn].mean()
    # direction
    z = R * np.exp(2j * al)
    ov = z[out].sum() / R[out].sum(); F['dir_all_x'] = ov.real; F['dir_all_y'] = ov.imag; F['dir_all_abs'] = abs(ov)
    rad = np.arctan2(-(yy - cy), xx - cx)  # direction outwards, up positive
    rel = z * np.exp(-2j * rad)
    for e0, e1 in ((0, .15), (.15, .3), (.3, .5), (.5, .8), (.8, 1.3)):
        zz = (D > e0) & (D <= e1); F[f'radial_{e0}_{e1}'] = (rel[zz].sum() / R[zz].sum()).real; F[f'radialim_{e0}_{e1}'] = abs((rel[zz].sum() / R[zz].sum()).imag)
        F[f'dirx_{e0}_{e1}'] = (z[zz].sum() / R[zz].sum()).real
    # direction coherence in windows of several sizes
    for s in (6, 10, 15, 20, 30):
        w = ndi.gaussian_filter(R * out, s, mode='constant'); c = np.hypot(ndi.gaussian_filter(z.real * out, s, mode='constant'), ndi.gaussian_filter(z.imag * out, s, mode='constant')) / np.maximum(w, 1e-9)
        wo = ndi.gaussian_filter(out.astype(float), s, mode='constant'); ok = out & (wo > .4)
        F[f'coh_{s}'] = c[ok].mean(); F[f'coh_sd_{s}'] = c[ok].std(); F[f'coh_p95_{s}'] = np.percentile(c[ok], 95)
    return F
if __name__ == '__main__':
    t = time.time(); out = {}
    for nm, L in (('real', REAL1), ('made', MADE1)):
        out[nm] = [feats(load(p)) for p in L]
    pickle.dump(out, open('bat1.pkl', 'wb')); print('s', time.time() - t)
