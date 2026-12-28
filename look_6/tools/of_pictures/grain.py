"""grain.py NAME=PICTURE[,PICTURE] ... : the grain in the dark middle of deep pictures, farther than 100 um from its rim: how heavy its tail is, how far the strength of the grain and its mean change from place to place (the spread of the local value under a bell of 50 and 100 um over what a grain without places would have, by shuffled blocks of 3 pixels), the size and number of its dots, how elongated they are."""
import sys, numpy as np, os
from PIL import Image
from scipy import ndimage as nd
sys.argv_ = sys.argv; HERE = os.path.dirname(os.path.abspath(__file__))
src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)


def one(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float); m = middle(im); d = nd.distance_transform_edt(m) * 3000 / im.shape[0]; q = d > 100; r = {}
    v = im[q]; r["mean"] = v.mean(); r["sd over mean"] = v.std() / v.mean(); r["p99 over mean"] = np.percentile(v, 99) / v.mean(); r["p90 over mean"] = np.percentile(v, 90) / v.mean(); r["black share"] = np.mean(v < 1.5)
    z = (im - v.mean()) / v.std(); r["skew"] = np.mean(z[q] ** 3); r["kurtosis"] = np.mean(z[q] ** 4) - 3
    rng = np.random.default_rng(1)
    def local(f, s): w = nd.gaussian_filter(q.astype(float), s); g = nd.gaussian_filter(np.where(q, f, 0.0), s) / np.maximum(w, 1e-9); return g[q & (w > 0.6)]
    yy, xx = np.nonzero(q); y0, y1, x0, x1 = yy.min(), yy.max(), xx.min(), xx.max(); b = 4
    blocks = [(y, x) for y in range(y0, y1 - b, b) for x in range(x0, x1 - b, b) if q[y:y + b, x:x + b].all()]
    for s, tag in ((5, "50um"), (10, "100um")):
        for f, name in ((im, "mean"), (np.where(im > np.percentile(v, 90), 1.0, 0.0), "dots")):
            real = local(f, s).std(); null = []
            for k in range(6):
                g = f.copy(); order = rng.permutation(len(blocks))
                for (y, x), j in zip(blocks, order): yy_, xx_ = blocks[j]; g[y:y + b, x:x + b] = f[yy_:yy_ + b, xx_:xx_ + b]
                null.append(local(g, s).std())
            r[f"places of the {name} {tag}"] = real / np.mean(null)
    t = np.percentile(v, 90); lab, n = nd.label((im > t) & q, np.ones((3, 3))); sizes = nd.sum(np.ones_like(im), lab, range(1, n + 1)); r["dots in mm2"] = n / (q.sum() * 1e-4); r["dot px"] = sizes.mean(); r["dot px p90"] = np.percentile(sizes, 90)
    ob = nd.find_objects(lab); el = []
    for i, sl in enumerate(ob):
        if sizes[i] < 5: continue
        yy, xx = np.nonzero(lab[sl] == i + 1); c = np.cov(np.vstack([yy, xx]) + 0.0) + np.eye(2) / 12; e = np.linalg.eigvalsh(c); el.append(np.sqrt(e[1] / e[0]))
    r["dot length to width"] = np.mean(el)
    pk = nd.maximum(im, lab, range(1, n + 1)); r["dot peak sd over mean"] = pk.std() / pk.mean()
    return r


sets = [(a.split("=")[0], [one(p) for p in a.split("=")[1].split(",")]) for a in sys.argv_[1:]]
print(f"{'':30s}" + "".join(f"{n[:16]:>18s}" for n, _ in sets))
for k in sets[0][1][0]: print(f"{k:30s}" + "".join(f"{np.mean([x[k] for x in s]):10.3f} ({np.std([x[k] for x in s], ddof=1) if len(s) > 1 else 0:5.3f})" for _, s in sets))
