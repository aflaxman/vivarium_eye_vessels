HEAD = '''"""%(doc)s
call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B %(name)s.py DEEP.png [DEEP.png ...]    prints: file, number   (10 um a pixel, row 0 on top, the fast direction is x)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi


def load(p):
    return np.asarray(Image.open(p).convert('L')).astype(np.float64)


def distance(a):
    """px to the outline of the dark middle, positive outside. The dark middle: the picture smoothed by 6 px lies below the half way from the
    darkest 400 px within 0.6 mm of the centre to the median beyond 1 mm; the largest piece, filled, opened by 4 px"""
    n = a.shape[0]; y, x = np.mgrid[:n, :n]; r = np.hypot(x - (n - 1) / 2, y - (n - 1) / 2)
    g = ndi.gaussian_filter(a, 6, mode='nearest')
    level = np.median(g[r > 100]); low = np.median(np.sort(g[r < 60])[:400])
    lab, k = ndi.label(g < low + 0.5 * (level - low))
    m = lab == 1 + int(np.argmax(ndi.sum((r < 40) & (lab > 0), lab, np.arange(1, k + 1))))
    m = ndi.binary_opening(ndi.binary_fill_holes(m), iterations=4)
    lab, k = ndi.label(m)
    if k > 1:
        m = lab == 1 + int(np.argmax(ndi.sum(m, lab, np.arange(1, k + 1))))
    return np.where(m, -ndi.distance_transform_edt(m), ndi.distance_transform_edt(~m))


def frame(a, b):
    f = np.zeros(a.shape, bool); f[b:-b, b:-b] = True
    return f


def skew(v):
    v = v - v.mean()
    return (v ** 3).mean() / (v ** 2).mean() ** 1.5


'''
TAIL = '''

if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, '%%.4f' %% number(load(p)%s))
'''
N = {}
N['n1_imprint'] = ("Imprint of the superficial capillaries in the deep picture: beyond 0.4 mm from the outline of the dark middle, the mean grey of the deep picture where the\nsuperficial one (NN_upper.png beside it, smoothed by 1 px) is in its 7th and 8th tenth of brightness, over that where it is in its 1st and 2nd tenth. 1 = no tie.", '''def number(a, u):
    o = frame(a, 12) & (distance(a) > 40)
    us = ndi.gaussian_filter(u, 1); q = np.percentile(us[o], [20, 60, 80])
    return a[o & (us > q[1]) & (us <= q[2])].mean() / a[o & (us <= q[0])].mean()
''', ", load(p.replace('_deep', '_upper'))")
N['n2_tail'] = ("The bright end of the greys: 99.9th over 95th percentile of the greys more than 0.1 mm outside the outline of the dark middle.", '''def number(a):
    v = a[frame(a, 12) & (distance(a) > 10)]
    return np.percentile(v, 99.9) / np.percentile(v, 95)
''', '')
N['n3_beads'] = ("Beads on the bright lines: at the brightest tenth of the places outside the dark middle (picture smoothed by 2 px), the skewness of a pixel less the mean of its\n8 neighbours. 0 = as many dark notches as bright beads.", '''def number(a):
    w = frame(a, 12) & (distance(a) > 10)
    l = a - (ndi.uniform_filter(a, 3) * 9 - a) / 8
    g = ndi.gaussian_filter(a, 2)
    return skew(l[w & (g > np.percentile(g[w], 90))])
''', '')
N['n4_points'] = ("Single bright points in the dark middle: more than 0.1 mm inside its outline, the skewness of a pixel less the mean of its left and right neighbour. 0 = even noise.", '''def number(a):
    l = a - ndi.convolve(a, np.array([[.5, 0, .5]]))
    return skew(l[distance(a) < -10])


def count(a):
    """points a square millimetre that stand more than 2.5 times the mean grey of the dark middle above both their neighbours to the left and right"""
    c = distance(a) < -10
    return ((a - np.maximum(np.roll(a, 1, 1), np.roll(a, -1, 1)) > 2.5 * a[c].mean()) & c).sum() / (c.sum() * 1e-4)
''', '')
N['n5_uneven'] = ("Unevenness of where the lines lie: the crests of the bright lines alone (1 on a crest, 0 beside it) outside the dark middle; the mean power of this map at waves of 170\nto 300 um over that at 65 to 90 um, all directions. The more the lines are bunched with gaps between, the larger.", '''def crest(a, thr=1.2):
    """a in units of its mean: places where the picture smoothed by 1 px is highest across the line, by the second derivatives at 1.5 px"""
    n = a.shape[0]; yy, xx = np.mgrid[:n, :n]
    s = ndi.gaussian_filter(a, 1.0); rr = ndi.gaussian_filter(a, 1.5, order=(2, 0)); cc = ndi.gaussian_filter(a, 1.5, order=(0, 2)); rc = ndi.gaussian_filter(a, 1.5, order=(1, 1))
    th = 0.5 * np.arctan2(2 * rc, rr - cc); e1 = rr * np.cos(th) ** 2 + 2 * rc * np.cos(th) * np.sin(th) + cc * np.sin(th) ** 2; e2 = rr + cc - e1
    th = np.where(e1 < e2, th, th + np.pi / 2); ny, nx = np.cos(th), np.sin(th)
    at = lambda k: ndi.map_coordinates(s, [yy + k * ny, xx + k * nx], order=1, mode='nearest')
    return (s >= at(1)) & (s > at(-1)) & (np.minimum(e1, e2) < 0) & (s > thr)


def number(a):
    n = a.shape[0]; reg = frame(a, 4) & (distance(a) > 12)
    b = crest(a / a[reg].mean()).astype(float)
    t = ndi.gaussian_filter(reg.astype(float), 4) * reg
    P = np.abs(np.fft.fft2((b - (b * t).sum() / t.sum()) * t)) ** 2
    q = np.fft.fftfreq(n); r = np.hypot(q[:, None], q[None, :])
    return P[(r > 1 / 30) & (r <= 1 / 17)].mean() / P[(r > 1 / 9) & (r <= 1 / 6.5)].mean()
''', '')
N['n6_along_x'] = ("Lines along the fast direction: outside the dark middle, the mean power of waves of 60 to 160 um whose direction lies within 8 degrees of y (that is of lines along x)\nover that of the waves of the same length in all other directions. 1 = no direction is preferred.", '''def number(a):
    n = a.shape[0]; reg = frame(a, 4) & (distance(a) > 12)
    t = ndi.gaussian_filter(reg.astype(float), 4) * reg
    P = np.abs(np.fft.fft2((a - (a * t).sum() / t.sum()) * t)) ** 2
    q = np.fft.fftfreq(n); fy, fx = np.meshgrid(q, q, indexing='ij'); r = np.hypot(fx, fy); an = np.degrees(np.arctan2(np.abs(fx), np.abs(fy)))
    b = (r > 1 / 16) & (r <= 1 / 6)
    return P[b & (an < 8)].mean() / P[b & (an >= 8)].mean()
''', '')
N['n7_row_shift'] = ("Shift of one row against the next along x: pieces of 0.6 mm of a row and of the row below, outside the dark middle: the share for which they agree best (correlation at\nshifts of -3..3 px, a parabola through the best) at more than half a pixel of shift.", '''def number(a):
    n = a.shape[0]; w = frame(a, 8) & (distance(a) > 10); L = 60; s = []
    def cc(u, v):
        u = u - u.mean(); v = v - v.mean(); return (u * v).sum() / np.sqrt((u * u).sum() * (v * v).sum() + 1e-9)
    for i in range(8, n - 9):
        for x0 in range(10, n - 10 - L, L):
            u = a[i, x0:x0 + L]
            if w[i, x0:x0 + L].mean() < .95 or u.std() < 5: continue
            r = np.array([cc(u, a[i + 1, x0 + k:x0 + k + L]) for k in range(-3, 4)]); j = int(r.argmax())
            if 0 < j < 6:
                den = r[j - 1] - 2 * r[j] + r[j + 1]; s.append(j - 3 + (0.5 * (r[j - 1] - r[j + 1]) / den if den < 0 else 0))
    return (np.abs(np.array(s)) > .5).mean()
''', '')
N['n8_beneath'] = ("The deep lines beneath the wider superficial vessels: 95th percentile of the deep greys beneath them (superficial picture smoothed by 2.5 px, its brightest 4 per cent\noutside the dark middle, pieces above 150 px) over that at 0.12 to 0.3 mm from them. 1 = the lines run on beneath a vessel as they are beside it.", '''def number(a, u):
    f = frame(a, 12); d = distance(a); w = f & (d > 15)
    us = ndi.gaussian_filter(u, 2.5); v = us > np.percentile(us[w], 96)
    lab, k = ndi.label(v); v = np.isin(lab, 1 + np.flatnonzero(ndi.sum(v, lab, np.arange(1, k + 1)) > 150))
    dv = ndi.distance_transform_edt(~v)
    return (np.percentile(a[w & v], 95) + 1) / (np.percentile(a[w & (dv > 12) & (dv <= 30)], 95) + 1)
''', ", load(p.replace('_deep', '_upper'))")
for k, (doc, body, arg) in N.items():
    open(k + '.py', 'w').write(HEAD % dict(doc=doc, name='/dev/shm/d/hunt/work_power/' + k) + body + TAIL % arg)
