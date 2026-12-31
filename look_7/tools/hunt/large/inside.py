from base import *
E = [-.8, -.5, -.4, -.3, -.2, -.15, -.1, -.05, 0, .05, .1]
yy, xx = np.mgrid[0:300, 0:300]
def f(a):
    m, lo, hi = middle(a); D = np.where(m, -ndi.distance_transform_edt(m), ndi.distance_transform_edt(~m)) / 100; o = D > .1
    return np.array([[q[(D > e0) & (D <= e1)].mean() if ((D > e0) & (D <= e1)).sum() > 100 else np.nan for e0, e1 in zip(E[:-1], E[1:])] for q in (a / a[o].mean(), (a < 1) * 1.0, (a > 25) * 1.0)])
T = {k: np.array([f(load(p)) for p in L]) for k, L in (('real', REAL1), ('made', MADE1))}
np.set_printoptions(precision=3, suppress=True, linewidth=200); print(E[:-1])
for q, nm in enumerate(['grey/mean outside', 'black share', 'share over 25']):
    for k in T: print(nm, k, np.nanmean(T[k][:, q], 0))
    print('   AUC', np.array([auc(T['real'][:, q, j], T['made'][:, q, j]) for j in range(len(E) - 1)]).round(2))
