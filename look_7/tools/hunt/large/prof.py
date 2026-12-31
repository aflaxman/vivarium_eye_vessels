from base import *
yy, xx = np.mgrid[0:300, 0:300]
E = np.array([0, .05, .1, .15, .2, .3, .4, .5, .6, .7, .8, .9, 1.0, 1.1, 1.25, 1.5])
def prof(a):
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100
    R, al, l2 = hessian_ridge(a, 1.5); g1 = ndi.gaussian_filter(a, 1); hp = np.abs(a - ndi.gaussian_filter(a, 2.0)); bl = a < 1
    lab = np.digitize(D, E) - 1; lab[m] = -1
    r = []
    for q in (a, R, bl * 1.0, hp, (a > np.quantile(a[~m], .9)) * 1.0):
        r.append([q[lab == i].mean() if (lab == i).sum() > 150 else np.nan for i in range(len(E) - 1)])
    r = np.array(r); far = D > .05
    n = np.array([(lab == i).sum() for i in range(len(E) - 1)])
    return np.array([r[0] / a[far].mean(), r[1] / R[far].mean(), (r[1] / r[0]) / (R[far].mean() / a[far].mean()), r[2], r[3] / r[0], r[4]]), n
P = {k: [prof(load(p)) for p in L] for k, L in (('real', REAL1), ('made', MADE1))}
np.set_printoptions(precision=3, suppress=True, linewidth=220)
print('from   ', E[:-1])
for j, nm in enumerate(['grey', 'ridge', 'ridge/grey', 'black share', 'highpass/grey', 'share over the 90th centile']):
    A = {k: np.array([p[0][j] for p in P[k]]) for k in P}
    print(nm); 
    for k in A: print('  ', k, np.nanmean(A[k], 0)); 
    print('   AUC ', np.array([auc(A['real'][:, i], A['made'][:, i]) for i in range(A['real'].shape[1])]))
print('pixels real', np.mean([p[1] for p in P['real']], 0).round()); print('pixels made', np.mean([p[1] for p in P['made']], 0).round())
