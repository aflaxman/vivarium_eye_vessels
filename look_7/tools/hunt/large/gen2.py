import re
src = open('gen.py').read(); ns = {}
exec(src.split("B = {}")[0], ns)
doc = ('Do both layers go dull at the same places? Correlation, over the places beyond 0.3 mm from the outline, between the crispness (line strength / grey, both averaged with a Gaussian of 0.08 mm) of the deep and of the upper picture of a scan, without the widest vessels of the upper layer and after the mean at each distance from the outline (steps of 0.1 mm) is taken off both. Opens NN_upper.png beside NN_deep.png.')
body = '''
def number(a, u):
    m = middle(a); D = outside(m); Ra, _ = ridge(a); Ru, _ = ridge(u)
    t = ndi.gaussian_filter(u, 3) - ndi.gaussian_filter(u, 12); wide = ndi.binary_dilation(t > np.quantile(t[D > .3], .9), iterations=3); o = (D > .1) & ~wide
    G = lambda q: ndi.gaussian_filter(q * o, 8, mode='constant'); ok = (D > .3) & (G(np.ones_like(a)) > .3); d = np.minimum((D[ok] * 10).astype(int), 13); r = []
    for q, R in ((a, Ra), (u, Ru)):
        C = (G(R) / np.maximum(G(q), 1e-3))[ok]; C = C / C.mean(); n = np.maximum(np.bincount(d, minlength=14), 1); r.append(C - (np.bincount(d, C, minlength=14) / n)[d])
    c = np.mean(r[0] * r[1]); return c / r[0].std() / r[1].std(), np.sign(c) * np.sqrt(abs(c)), r[0].std(), r[1].std()

if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, *[f'{v:.4f}' for v in number(load(p), load(p.replace('_deep', '_upper')))])
'''
open('n8_both_dull.py', 'w').write(ns['HEAD'].format(doc=doc, name='n8_both_dull', cols='spread of the shared part, spread of each layer') + body)
