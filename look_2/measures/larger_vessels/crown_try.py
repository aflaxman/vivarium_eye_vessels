import sys, time
sys.path.insert(0, "/dev/shm/look2/src_f")
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from vivarium_eye_vessels.retina import crowns, tissue
rng = np.random.default_rng(3); H = rng.uniform(-1.5, 1.5, (22, 2)); H = H[np.hypot(*H.T) > 0.6]; key = tissue.seed_key(3); names = tissue.hash_u64(key, tissue.STREAMS["pathway"], np.arange(len(H))); out = lambda u, v: np.hypot(u, v) - 0.4
t = time.time(); c = crowns.grow(names, H[:, 0], H[:, 1], H, out, 0.0062); t = time.time() - t; L = Image.new("L", (900, 900), 0); D = ImageDraw.Draw(L)
for i in np.flatnonzero(c.parent >= 0):
    j = c.parent[i]; D.line([(300 * (c.x[i] + 1.5), 300 * (1.5 - c.y[i])), (300 * (c.x[j] + 1.5), 300 * (1.5 - c.y[j]))], fill=255, width=max(1, int(round(c.lumen[i] * 390))))
L.save("/dev/shm/look2/crowns.png"); near = cKDTree(np.c_[c.x, c.y]).query(np.c_[c.x, c.y], k=12); other = np.where(c.foot[near[1]] != c.foot[:, None], near[0], 9).min(); print(len(H), "feet", len(c.x), "nodes", round(t, 2), "s; two crowns", round(1000 * other, 1), "um;", len(np.unique(c.name)) == len(c.name))
part = np.arange(5, 12); near_them = cKDTree(H).query_ball_point(H[part], 1.0); some = np.unique(np.concatenate(near_them)).astype(int); d = crowns.grow(names[part], H[part, 0], H[part, 1], H[some], out, 0.0062)
for k, f in enumerate(part):
    a, b = np.flatnonzero(c.foot == f), np.flatnonzero(d.foot == k); assert np.array_equal(c.x[a], d.x[b]) and np.array_equal(c.lumen[a], d.lumen[b]) and np.array_equal(c.name[a], d.name[b])
print("the same crowns from fewer feet")
