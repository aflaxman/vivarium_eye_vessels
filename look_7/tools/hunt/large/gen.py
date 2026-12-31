HEAD = '''"""{doc}
Call: /opt/vml/bin/python -B {name}.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: file, the number, further columns ({cols})"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
YY, XX = np.mgrid[0:300, 0:300]

def load(p):
    return np.asarray(Image.open(p).convert('L'), dtype=float)

def middle(a, s=5.0):
    """mask of the dark middle: grey smoothed with a Gaussian of 0.05 mm, under half way between its core and the picture beyond 1 mm; the piece about its darkest place (within 0.5 mm of the centre), holes filled"""
    g = ndi.gaussian_filter(a, s, mode='reflect'); w = ndi.gaussian_filter(a, 12, mode='reflect')
    w = np.where(np.hypot(YY - 150, XX - 150) < 50, w, 1e9); cy, cx = np.unravel_index(np.argmin(w), w.shape)
    r = np.hypot(YY - cy, XX - cx); lab, _ = ndi.label(g < (g[r < 15].mean() + np.median(g[r > 100])) / 2)
    return ndi.binary_fill_holes(lab == lab[cy, cx])

def ridge(a, s=1.5):
    """strength of a bright line at every place (minus the second derivative across it, Gaussian of 15 um) and its direction in radians (0 along a row, positive = rising to the right)"""
    xx = ndi.gaussian_filter(a, s, order=(0, 2), mode='reflect'); yy = ndi.gaussian_filter(a, s, order=(2, 0), mode='reflect'); xy = ndi.gaussian_filter(a, s, order=(1, 1), mode='reflect')
    return np.maximum(np.hypot((xx - yy) / 2, xy) - (xx + yy) / 2, 0) * s * s, -0.5 * np.arctan2(2 * xy, xx - yy)

def outside(m):
    """distance from the outline of the dark middle in mm, 0 within"""
    return ndi.distance_transform_edt(~m) / 100

def sides(m):
    """masks of the four sides (right, above, left, below), 90 degrees each, about the centroid of the dark middle"""
    cy, cx = ndi.center_of_mass(m); an = np.rad2deg(np.arctan2(-(YY - cy), XX - cx)) % 360
    return [np.abs((an - c + 180) % 360 - 180) <= 45 for c in (0, 90, 180, 270)]
'''
TAIL = '''
if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, *[f'{v:.4f}' for v in number(load(p))])
'''
B = {}
B['n1_crisp_near_far'] = ('How much the lines stand out of their ground close to the dark middle against far from it: (mean line strength / mean grey) at 0.05 to 0.3 mm from the outline, divided by the same beyond 0.5 mm.', 'line strength near/far, grey near/far', '''
def number(a):
    m = middle(a); D = outside(m); R, _ = ridge(a); n = (D > .05) & (D <= .3); f = D > .5
    return (R[n].mean() / a[n].mean()) / (R[f].mean() / a[f].mean()), R[n].mean() / R[f].mean(), a[n].mean() / a[f].mean()
''')
B['n2_crisp_above_beside'] = ('Mean line strength / mean grey above and below the dark middle divided by the same left and right of it, both at 0.4 to 0.9 mm from the outline.', 'above/below, left/right', '''
def number(a):
    m = middle(a); D = outside(m); R, _ = ridge(a); z = (D > .4) & (D < .9); r, t, l, b = [R[z & s].mean() / a[z & s].mean() for s in sides(m)]
    return (t + b) / (l + r), t / b, l / r
''')
B['n3_dull_edges'] = ('Share of the strips of 0.5 mm at the top and at the bottom edge that is dull: line strength / grey, both averaged with a Gaussian of 0.1 mm, under 0.87 of the median of that over the picture beyond 0.3 mm from the outline.', 'the same share in the strips at the left and right edge, largest dull place in mm2', '''
def number(a):
    m = middle(a); D = outside(m); R, _ = ridge(a); o = ~m; G = lambda q: ndi.gaussian_filter(q * o, 10, mode='constant')
    C = G(R) / np.maximum(G(a), 1e-3); f = D > .3; d = f & (C < .87 * np.median(C[f])); e = f & ((YY < 50) | (YY >= 250)); s = f & ~e & ((XX < 50) | (XX >= 250))
    lab, n = ndi.label(d); return d[e].mean(), d[s].mean(), (np.bincount(lab.ravel())[1:].max() if n else 0) / 1e4
''')
B['n4_outer_rows'] = ('Mean grey of the outermost row at the top and at the bottom divided by the mean of the three rows next to each.', 'spread the same, black share the same, outermost columns the same', '''
def number(a):
    o, i = [0, 299], [1, 2, 3, 296, 297, 298]
    return a[o].mean() / a[i].mean(), a[o].std() / a[i].std(), (a[o] < 1).mean() / max((a[i] < 1).mean(), 1e-3), a[:, o].mean() / a[:, i].mean()
''')
B['n5_level_lines'] = ('Lean of all lines to the rows: the mean of cos(2 x angle to the row), weighted by line strength, beyond 0.1 mm from the outline, the mean of the four sides (1 = all level, 0 = as many level as upright, -1 = all upright).', 'beside the dark middle, above and below it, grey steps along the rows / across them', '''
def number(a):
    m = middle(a); D = outside(m); R, al = ridge(a); z = D > .1; v = [(R[z & s] * np.cos(2 * al[z & s])).sum() / R[z & s].sum() for s in sides(m)]
    return np.mean(v), (v[0] + v[2]) / 2, (v[1] + v[3]) / 2, np.abs(np.diff(a, axis=1)).mean() / np.abs(np.diff(a, axis=0)).mean()
''')
B['n6_core_black'] = ('Share of black pixels (grey 0) within 0.2 mm of the centroid of the dark middle.', 'mean grey there, spread/mean there, black share at 0.1 to 0.2 mm inside the outline', '''
def number(a):
    m = middle(a); cy, cx = ndi.center_of_mass(m); c = a[np.hypot(YY - cy, XX - cx) < 20]; Di = ndi.distance_transform_edt(m); r = a[(Di > 10) & (Di <= 20)]
    return (c < 1).mean(), c.mean(), c.std() / c.mean(), (r < 1).mean()
''')
B['n7_whorls'] = ('How strongly lines run AROUND a point: for every point the mean of -cos(2 x (direction of the line - direction to the point)), weighted by line strength and 1/distance, over the places 0.03 to 0.15 mm from it (1 = rings, -1 = a star); the mean of the ten highest separate maxima of a picture (0.12 mm apart, beyond 0.1 mm from the outline).', 'separate maxima over 0.33 a mm2, the mean of the ten strongest stars by the same rule', '''
def number(a):
    m = middle(a); D = outside(m); R, al = ridge(a); o = ~m; n = 15; y, x = np.mgrid[-n:n+1, -n:n+1]; r = np.hypot(y, x); w = ((r >= 3) & (r <= 15)) / np.maximum(r, 1); k = w * np.exp(-2j * np.arctan2(-y, x))
    from scipy.signal import fftconvolve as fc
    S = fc(R * np.exp(2j * al) * o, k, mode='same').real / np.maximum(fc(R * o, w, mode='same'), 1e-9); ok = (D > .1) & (fc(o * 1.0, w, mode='same') > .85 * w.sum())
    pk = lambda q: np.sort(q[(q == ndi.maximum_filter(q, size=25)) & ok])[::-1]
    v = pk(-S); return v[:10].mean(), (v > .33).sum() / ok.sum() * 1e4, pk(S)[:10].mean()
''')
B['n8_ragged_outline'] = ('Length of the outline of the dark middle divided by that of a circle of the same area (1 = a circle).', 'area in mm2, width, height in mm', '''
def number(a):
    from skimage import measure
    m = middle(a); c = max(measure.find_contours(ndi.gaussian_filter(m.astype(float), 1.0), .5), key=len); L = np.hypot(*np.diff(c, axis=0).T).sum(); r, k = np.nonzero(m)
    return L / (2 * np.sqrt(np.pi * m.sum())), m.sum() / 1e4, (k.max() - k.min() + 1) / 100, (r.max() - r.min() + 1) / 100
''')
for n, (doc, cols, body) in B.items():
    open(n + '.py', 'w').write(HEAD.format(doc=doc, name=n, cols=cols) + body + TAIL)
print(list(B))
