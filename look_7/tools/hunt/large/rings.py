from bat2 import *
def top(a, r0, r1, sign, n=3, dist=20):
    m, lo, hi = middle(a); D = ndi.distance_transform_edt(~m) / 100; out = ~m
    R, al, _ = hessian_ridge(a, 1.5); z = R * np.exp(2j * al)
    S, wo = star_map(R, z, out, r0, r1); ok = (D > .1) & (wo > .85); P = peaks(sign * S, ok, dist, .05); v = np.array([sign * S[tuple(q)] for q in P]); o = np.argsort(-v)[:n]
    return [(P[i], v[i]) for i in o]
def crop(a, c, h=25):
    b = np.pad(a, h, mode='constant'); r, k = c; return b[r:r+2*h+1, k:k+2*h+1]
if __name__ == '__main__':
    for sign, nm in ((-1, 'rings'), (1, 'stars')):
        ims, labs = [], []
        for kind, L in (('real', REAL1[::4][:8]), ('made', MADE1[::3][:8])):
            for p in L:
                a = load(p); 
                for c, v in top(a, 3, 15, sign, 1) + top(a, 5, 25, sign, 1): ims.append(crop(a, c) * 1.5); labs.append(f'{kind} {p[-11:-9]} y{c[0]} x{c[1]} {v:.2f}')
        print(nm, sheet(ims, labs, 8, 4.3, f'{nm}.png'))
