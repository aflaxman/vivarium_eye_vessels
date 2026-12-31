import importlib, numpy as np
from scipy import ndimage as ndi
from lib import load, REAL1, MADE1
M = {k: importlib.import_module(k) for k in ('n1_crisp_near_far', 'n2_crisp_above_beside', 'n3_dull_edges', 'n4_outer_rows', 'n5_level_lines', 'n6_core_black', 'n7_whorls', 'n8_ragged_outline')}
np.set_printoptions(precision=3, suppress=True)
f = lambda k, a: np.array(M[k].number(a)).round(3)
yy, xx = np.mgrid[0:300, 0:300]; rng = np.random.default_rng(1)
# a texture that is the same everywhere, with a round dark middle of 0.6 mm radius
t = ndi.gaussian_filter(rng.normal(size=(300, 300)), 1.5); t = np.clip(40 + 40 * t / t.std(), 0, 255); disc = np.hypot(yy - 150, xx - 150) < 60; a = np.where(disc, 8 + 4 * rng.random((300, 300)), t)
print('even texture, round middle: 1 near/far', f('n1_crisp_near_far', a), ' 2 above/beside', f('n2_crisp_above_beside', a), ' 8 outline', f('n8_ragged_outline', a), 'circle of 0.6 mm: area', np.pi * .36)
b = a.copy(); veil = np.hypot(yy - 150, xx - 150) < 90; b[veil & ~disc] = 0.5 * (b[veil & ~disc] - 40) + 40; print('texture of half the depth within 0.3 mm of the outline: 1', f('n1_crisp_near_far', b))
r = load(REAL1[0]); print('real 1 and turned by 90 degrees: 2', f('n2_crisp_above_beside', r), f('n2_crisp_above_beside', np.rot90(r)), ' 5', f('n5_level_lines', r), f('n5_level_lines', np.rot90(r)))
q = r.copy(); q[:40] = ndi.gaussian_filter(q, 2)[:40]; print('real 1, and with its top 0.4 mm blurred: 3', f('n3_dull_edges', r), f('n3_dull_edges', q))
q = r.copy(); q[[0, 299]] *= 1.1; print('real 1, and outermost rows times 1.1: 4', f('n4_outer_rows', r), f('n4_outer_rows', q))
q = r.copy() + 1; q[rng.random(q.shape) < .3] = 0; print('30 of 100 pixels black: 6', f('n6_core_black', q))
s = np.zeros((300, 300)); s[(np.abs(np.hypot(yy - 60, xx - 60) - 9) < .7)] = 200; s = ndi.gaussian_filter(s, 1) + 2 * rng.random(s.shape); s = np.where(disc, 0, s + 1)
v = M['n7_whorls'].number(s); print('one drawn ring of 0.09 mm: 7 (its ten highest hold the ring once)', np.round(v, 3))
# a square middle: outline 1.128 of a circle's (its corners are rounded by the smoothing)
sq = (np.abs(yy - 150) < 55) & (np.abs(xx - 150) < 55); print('square middle: 8', f('n8_ragged_outline', np.where(sq, 8, t)))
