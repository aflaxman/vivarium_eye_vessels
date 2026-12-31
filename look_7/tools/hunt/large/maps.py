from base import *
import pickle
def grids(a):
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; out = D > .15
    R, al, _ = hessian_ridge(a, 1.5); z = R * np.exp(2j * al)
    n = 10; k = 30; B = lambda q: q.reshape(n, k, n, k).sum((1, 3))
    w = B(out * 1.0); w[w < 300] = np.nan
    mu = B(a * out) / w; r = B(R * out) / w; dx = B(z.real * out) / B(R * out); dy = B(z.imag * out) / B(R * out); sd = np.sqrt(B(a * a * out) / w - mu**2)
    blk = B((a < 1) * out) / w
    return [mu / np.nanmean(mu), r / np.nanmean(r), dx, dy, (sd / mu) / np.nanmean(sd / mu), blk], a[:, :12].mean(0) / a[out].mean(), a[:, -12:].mean(0) / a[out].mean(), a[:12].mean(1) / a[out].mean(), a[-12:].mean(1) / a[out].mean()
G = {k: [grids(load(p)) for p in L] for k, L in (('real', REAL1), ('made', MADE1))}
np.set_printoptions(precision=2, suppress=True, linewidth=200)
for j, nm in enumerate(['grey', 'ridge', 'dir x', 'dir y', 'contrast', 'black share']):
    for k in ('real', 'made'):
        print(nm, k); print(np.nanmean([g[0][j] for g in G[k]], axis=0))
for j, nm in ((1, 'left columns 0..11'), (2, 'right columns 288..299'), (3, 'top rows 0..11'), (4, 'bottom rows 288..299')):
    for k in ('real', 'made'):
        v = np.array([g[j] for g in G[k]]); print(nm, k, v.mean(0)); print('      sd', v.std(0))
