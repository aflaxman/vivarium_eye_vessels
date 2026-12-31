from base import *
def cmap(a, s=10):
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; out = D > .05
    R, al, l2 = hessian_ridge(a, 1.5); w = np.maximum(ndi.gaussian_filter(out * 1.0, s, mode='constant'), 1e-6)
    C = ndi.gaussian_filter(R * out, s, mode='constant') / w / np.maximum(ndi.gaussian_filter(a * out, s, mode='constant') / w, 1)
    C = C / np.median(C[out & (w > .4)]); r = 128 + (C - 1) * 420; r[~out] = 0; return r
print(sheet(MADE1, [f'made {i}' for i in range(1, 25)], 8, 0.7, 'crisp_made.png', fn=cmap)); print(sheet(REAL1, [f'real {i}' for i in range(1, 35)], 8, 0.7, 'crisp_real.png', fn=cmap))
