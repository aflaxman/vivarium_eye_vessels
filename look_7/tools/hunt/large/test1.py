from base import *
# drawing: a line rising to the right at 30 degrees up; horizontal; vertical
from skimage.draw import line_aa
def draw(ang):
    a = np.zeros((300, 300)); 
    L = 100; t = np.deg2rad(ang)
    r0, c0 = 150 + L*np.sin(t), 150 - L*np.cos(t); r1, c1 = 150 - L*np.sin(t), 150 + L*np.cos(t)
    rr, cc, v = line_aa(int(round(r0)), int(round(c0)), int(round(r1)), int(round(c1)))
    a[rr, cc] = v * 200
    return ndi.gaussian_filter(a, 1.2)
for ang in (0, 30, 60, 90, 120, 150):
    a = draw(ang); sk, R, al = lines(a)
    z = np.exp(2j * al[sk]); print(ang, sk.sum(), np.rad2deg(np.angle(z.mean()) / 2) % 180, abs(z.mean()).round(3))
# dark middle: an ellipse 100 wide 60 high
yy, xx = np.mgrid[0:300, 0:300]
rng = np.random.default_rng(0)
a = np.where(((xx-160)/50)**2 + ((yy-140)/30)**2 < 1, 10, 40) + rng.normal(0, 10, (300, 300)); m, lo, hi = middle(np.clip(a, 0, 255))
p = measure.regionprops(m.astype(int))[0]; print('middle', m.sum(), np.pi*50*30, p.bbox, p.centroid)
for f in (REAL1[0], REAL1[8], MADE1[0], MADE1[6]):
    a = load(f); m, lo, hi = middle(a); p = measure.regionprops(m.astype(int))[0]; sk, R, al = lines(a)
    print(f[-14:], m.sum(), p.bbox, round(lo,1), round(hi,1), 'lines px', sk[~m].sum())
