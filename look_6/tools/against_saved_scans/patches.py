"""patches.py OUT.png SIM_PATTERN REAL_PATTERN LAYER MODEL.pt ... : the patches (64 x 64 px) outside the dark middle that the nets hold for most real among the real scans (upper block) and for most simulated among the simulated ones (lower block), a picture at most twice, by models that did not see the picture; and in a third block the simulated ones held for most real"""
import glob, os, sys
import numpy as np
SIM, REAL, LAYER, M = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]; out = sys.argv[1]
sys.argv = ["critic.py", "score", "/dev/null", LAYER, "--"]
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); src = open(os.path.join(sys.path[0], "critic.py")).read().split("if sys.argv[1] ==")[0]; exec(src)
models = []
for f in M: d = torch.load(f); net = Net(); net.load_state_dict(d["net"]); net.eval(); models.append((d["fold"], net))
def maps(f):
    e = eye(f); a = nd.gaussian_filter(load(f), sum(BLUR) / 2); a = a + GRAIN * np.random.default_rng([e, 9]).normal(size=a.shape); use = [m for (k, n), m in models if e % n == k]
    with torch.no_grad(): z = np.mean([m.map(torch.from_numpy(a[None, None].astype(np.float32)))[0].numpy() for m in use], axis=0)
    return a, nd.uniform_filter(z, 8)
def best(P, sign, n=18):
    c = []
    for f in sorted(glob.glob(P)):
        if eye(f) == 62 and "good" in f: continue
        a, z = maps(f); s = 300 // z.shape[0] if z.shape[0] else 8; got = []
        for i in range(4, z.shape[0] - 4):
            for j in range(4, z.shape[1] - 4):
                y, x = int((i + .5) * 300 / z.shape[0]), int((j + .5) * 300 / z.shape[1])
                if np.hypot(y - 150, x - 150) < 70 or not (34 <= y < 266 and 34 <= x < 266): continue
                got.append((sign * z[i, j], y, x))
        got.sort(reverse=True); took = []
        for v, y, x in got:
            if all(np.hypot(y - q[1], x - q[2]) > 60 for q in took): took.append((v, y, x))
            if len(took) == int(os.environ.get("EACH", "2")): break
        c += [(v, f, a[y - 32:y + 32, x - 32:x + 32]) for v, y, x in took]
    c.sort(key=lambda t: -t[0]); return c[:n]
def block(c):
    im = [np.asarray(Image.fromarray(np.uint8(np.clip(nd.gaussian_filter(p, 0) / 2.2, 0, 1) * 255)).resize((192, 192), Image.BICUBIC)) for _, _, p in c]; rows = [np.concatenate([np.pad(q, 3, constant_values=90) for q in im[i:i + 9]], 1) for i in range(0, len(im), 9)]; return np.concatenate(rows, 0)
B = [block(best(REAL, 1)), block(best(SIM, -1)), block(best(SIM, 1))]; w = B[0].shape[1]; bar = np.full((14, w), 200, np.uint8)
Image.fromarray(np.concatenate([B[0], bar, B[1], bar, B[2]], 0)).save(out); print(B[0].shape)
