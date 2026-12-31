from base import *
E = np.array([0, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.0, 1.25, 1.6])
names = ['R1/R3', 'lines mm/mm2 t=12', 'lines mm/mm2 t=20', 'line grey / mean grey', 'ground grey (30th centile)', 'line R median', 'grey between lines', 'dir along outline (strong)', 'dir x', 'gap: mean dist to a line t12 um', 'sd/mean', 'R1', 'R2.5', 'R4']
def prof(a):
    m, lo, hi = middle(a); Do = ndi.distance_transform_edt(~m); D = Do / 100
    p = measure.regionprops(m.astype(int))[0]
    R, al, l2 = hessian_ridge(a, 1.5); R1 = hessian_ridge(a, 1.0)[0]; R3 = hessian_ridge(a, 3.0)[0]; R25 = hessian_ridge(a, 2.5)[0]; R4 = hessian_ridge(a, 4.0)[0]
    lab = np.digitize(D, E) - 1; lab[m] = -1; n = len(E) - 1; mean = a[D > .05].mean()
    sk12 = lines(a, 1.5, t=12.)[0]; sk20 = lines(a, 1.5, t=20.)[0]; near = ndi.distance_transform_edt(~sk12)
    # direction of the outline: gradient of a smoothed distance
    Ds = ndi.gaussian_filter(Do, 8); gy, gx = np.gradient(Ds); norm = np.arctan2(-gy, gx)  # outwards, up positive
    tang = np.cos(2 * (al - norm - np.pi / 2))  # 1 = along the outline
    out = np.full((len(names), n), np.nan)
    for i in range(n):
        z = lab == i
        if z.sum() < 150: continue
        s = z & sk12; g = z & (near > 2.5)
        out[:, i] = [R1[z].mean() / R3[z].mean(), s.sum() / z.sum() * 100, (z & sk20).sum() / z.sum() * 100, a[s].mean() / a[z].mean(), np.percentile(a[z], 30) / mean, np.median(R[s]) / np.median(R[sk12 & (D > .05)]), a[g].mean() / mean, (tang[z] * R[z]).sum() / R[z].sum(), (np.cos(2 * al[z]) * R[z]).sum() / R[z].sum(), near[z].mean() * 10, a[z].std() / a[z].mean(), R1[z].mean() / R1[D > .05].mean(), R25[z].mean() / R25[D > .05].mean(), R4[z].mean() / R4[D > .05].mean()]
    return out
P = {k: np.array([prof(load(p)) for p in L]) for k, L in (('real', REAL1), ('made', MADE1))}
np.set_printoptions(precision=3, suppress=True, linewidth=220); print('from   ', E[:-1])
for j, nm in enumerate(names):
    print(nm)
    for k in P: print('  ', k, np.nanmean(P[k][:, j], 0))
    print('   AUC ', np.array([auc(P['real'][:, j, i], P['made'][:, j, i]) for i in range(len(E) - 1)]))
