from base import *
def cr(k, i, x, y, h=35, lay='deep', g=1.5):
    a = load(f'{ROOT}/{k}/{i:02d}_{lay}.png'); y0 = int(np.clip(y - h, 0, 300 - 2 * h)); x0 = int(np.clip(x - h, 0, 300 - 2 * h)); return ndi.zoom(a[y0:y0 + 2 * h, x0:x0 + 2 * h] * g, 70 / (2 * h), order=1)
S = [('whorl', 'real', 17, 43, 116, 35, 'deep'), ('whorl', 'real', 9, 58, 150, 35, 'deep'), ('level, above', 'real', 28, 149, 83, 35, 'deep'), ('beside', 'real', 24, 230, 150, 35, 'deep'), ('beside', 'real', 8, 245, 150, 35, 'deep'), ('core', 'real', 10, 151, 160, 25, 'deep'),
     ('whorl', 'made', 22, 234, 108, 35, 'deep'), ('whorl', 'made', 11, 60, 150, 35, 'deep'), ('level, above', 'made', 5, 151, 41, 35, 'deep'), ('beside', 'made', 9, 262, 150, 35, 'deep'), ('beside', 'made', 16, 240, 150, 35, 'deep'), ('core', 'made', 23, 143, 147, 25, 'deep'),
     ('dull', 'real', 5, 265, 35, 35, 'deep'), ('dull', 'real', 5, 265, 35, 35, 'upper'), ('dullest', 'made', 16, 57, 227, 35, 'deep'), ('dullest', 'made', 16, 57, 227, 35, 'upper'), ('top rows', 'real', 7, 150, 5, 14, 'deep'), ('top rows', 'made', 16, 150, 5, 14, 'deep')]
print(sheet([cr(*s[1:6], lay=s[6], g=(2.5 if s[0] == 'core' else 1.5 if s[6] == 'deep' else 1.0)) for s in S], [f'{s[0]}: {s[1]} {s[2]} x{s[3]} y{s[4]} {s[6] if s[6] == "upper" else ""}' for s in S], 6, 4.4, 'examples.png'))
