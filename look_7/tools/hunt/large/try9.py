from base import *
import pickle
yy, xx = np.mgrid[0:300, 0:300]
def f(p):
    F = {}; a = load(p); u = load(p.replace('_deep', '_upper'))
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100
    ub = ndi.gaussian_filter(u, 3); th = ub - ndi.gaussian_filter(u, 12); wide = ndi.binary_dilation(th > np.quantile(th[D > .3], .9), iterations=3)
    o = (D > .1) & ~wide; Ra = hessian_ridge(a, 1.5)[0]; Ru = hessian_ridge(u, 1.5)[0]
    for s in (8, 12, 16):
        w = ndi.gaussian_filter(o * 1.0, s, mode='constant'); G = lambda q: ndi.gaussian_filter(q * o, s, mode='constant'); ok = (D > .3) & (w > .3)
        Ca, Cu = G(Ra) / np.maximum(G(a), 1e-3), G(Ru) / np.maximum(G(u), 1e-3); F[f'both_crisp_{s}'] = np.corrcoef(Ca[ok], Cu[ok])[0, 1]; F[f'both_ridge_{s}'] = np.corrcoef(G(Ra)[ok] / w[ok], G(Ru)[ok] / w[ok])[0, 1]; F[f'both_grey_{s}'] = np.corrcoef(G(a)[ok] / w[ok], G(u)[ok] / w[ok])[0, 1]
        F[f'upper_crisp_sd_{s}'] = Cu[ok].std() / Cu[ok].mean(); F[f'deep_crisp_sd_{s}'] = Ca[ok].std() / Ca[ok].mean()
        d2 = lambda C: C < .87 * np.median(C[ok]); F[f'dull_both_{s}'] = (d2(Ca) & d2(Cu))[ok].mean(); F[f'dull_deep_nw_{s}'] = d2(Ca)[ok].mean(); F[f'dull_upper_nw_{s}'] = d2(Cu)[ok].mean()
        e = ok & ((yy < 50) | (yy >= 250)); F[f'dull_edges_nw_{s}'] = d2(Ca)[e].mean(); F[f'dull_edges_upper_{s}'] = d2(Cu)[e].mean()
    # wide vessels of the upper layer: share of the top and bottom strips they take
    F['wide_share_tb'] = wide[(yy < 50) | (yy >= 250)].mean(); F['wide_share_lr'] = wide[(xx < 50) | (xx >= 250)].mean()
    # really wide ones: smoothing at 4 px, 60 % of the brightest level
    t = ndi.gaussian_filter(u, 4); F['vwide_tb'] = (t[(yy < 50) | (yy >= 250)] > 100).mean(); F['vwide_all'] = (t > 100).mean()
    q = t > 100
    if q.sum() > 100: F['deep_under_vwide_sd'] = a[q].std() / a[D > .3].std(); F['deep_under_vwide_grey'] = a[q].mean() / a[D > .3].mean(); F['deep_under_vwide_black'] = (a[q] < 1).mean() / (a[D > .3] < 1).mean(); F['deep_under_vwide_R'] = Ra[q].mean() / Ra[D > .3].mean()
    # near/far crispness of the upper picture by the same rule
    F['K_upper'] = (Ru[(D > .05) & (D <= .3)].mean() / u[(D > .05) & (D <= .3)].mean()) / (Ru[D > .5].mean() / u[D > .5].mean())
    return F
d = {'real': [f(p) for p in REAL1], 'made': [f(p) for p in MADE1]}; pickle.dump(d, open('try9.pkl', 'wb'))
