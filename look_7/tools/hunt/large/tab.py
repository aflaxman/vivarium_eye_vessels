from base import *
yy, xx = np.mgrid[0:300, 0:300]; E = [.0, .05, .15, .3, .5, .7, .9, 1.2]
def tab(a):
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; cy, cx = ndi.center_of_mass(m); R, al, l2 = hessian_ridge(a, 1.5); an = np.rad2deg(np.arctan2(-(yy - cy), xx - cx)) % 360; o = D > .05
    z = R * np.exp(2j * al); bl = a < 1
    T = np.full((6, 4, len(E) - 1), np.nan)
    for i, c0 in enumerate((0, 90, 180, 270)):
        s = np.abs((an - c0 + 180) % 360 - 180) <= 45
        for j in range(len(E) - 1):
            q = s & (D > E[j]) & (D <= E[j+1])
            if q.sum() < 150: continue
            T[:, i, j] = [(R[q].mean() / a[q].mean()) / (R[o].mean() / a[o].mean()), R[q].mean() / R[o].mean(), a[q].mean() / a[o].mean(), bl[q].mean(), (z[q].sum() / R[q].sum()).real, q.sum() / 1e4]
    return T
T = {k: np.array([tab(load(p)) for p in L]) for k, L in (('real', REAL1), ('made', MADE1))}
np.set_printoptions(precision=3, suppress=True, linewidth=200)
print('from', E[:-1])
for q, nm in enumerate(['crispness', 'ridge', 'grey', 'black', 'dir x', 'area mm2']):
    print(nm)
    for i, s in enumerate(['right', 'top', 'left', 'bottom']):
        print('  ', s, 'real', np.nanmean(T['real'][:, q, i], 0), ' made', np.nanmean(T['made'][:, q, i], 0), ' AUC', np.array([auc(T['real'][:, q, i, j], T['made'][:, q, i, j]) for j in range(len(E) - 1)]).round(2))
