"""Do lines have a parallel neighbour? Places on the crest of a strong line (line strength in the upper 15 of 100, highest across the line), beyond 0.1 mm from the outline of the dark middle; at U px to either side of it, and up to 0.03 mm along it, the line strength (as a share of the mean) times cos(2 x angle between the two lines).
Call: beside.py PATH_deep.png ... -> file, the mean at 70 to 90 um to the side, then the profile over 50 to 160 um"""
import sys, numpy as np
from n7_whorls import load, middle, ridge, outside, ndi
U = np.arange(5, 17); A = (-3, -2, -1, 0, 1, 2, 3)
def number(a, zone=(.1, 9)):
    m = middle(a); D = outside(m); R, al = ridge(a); o = D > .05; base = R[D > .1].mean(); thr = np.quantile(R[D > .1], .85); yy, xx = np.mgrid[0:300, 0:300]
    nx, ny = -np.sin(al), np.cos(al); s = lambda y, x: ndi.map_coordinates(R, [y, x], order=1, mode='constant')
    top = (R > thr) & (R >= s(yy - ny, xx + nx)) & (R >= s(yy + ny, xx - nx)) & (D > zone[0]) & (D <= zone[1]); P = np.argwhere(top); y, x = P.T.astype(float); t = al[top]; pr = []; st = []
    for u in U:
        q = n = r = 0.
        for e in (1, -1):
            for v in A:
                X = np.rint(x + v * np.cos(t) - e * u * np.sin(t)).astype(int); Y = np.rint(y - v * np.sin(t) - e * u * np.cos(t)).astype(int); k = (X >= 0) & (X < 300) & (Y >= 0) & (Y < 300); k[k] = o[Y[k], X[k]]
                q += (R[Y[k], X[k]] * np.cos(2 * (al[Y[k], X[k]] - t[k]))).sum(); r += R[Y[k], X[k]].sum(); n += k.sum()
        pr.append(q / n / base); st.append(r / n / base)
    pr = np.array(pr); return pr[(U >= 7) & (U <= 9)].mean(), pr, np.array(st)
if __name__ == '__main__':
    for p in sys.argv[1:]:
        v, pr, st = number(load(p)); print(p, f'{v:.4f}', *[f'{q:.3f}' for q in pr])
