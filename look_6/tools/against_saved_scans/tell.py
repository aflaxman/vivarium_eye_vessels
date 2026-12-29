"""tell.py NAME=PATTERN[:KEYS] ... real=PATTERN  (MODE=lines|grey, FOLDS, STEPS, SEEDS) : how well a small network that is taught on some eyes tells
the drawing of other eyes from that of real scans, for every family by itself (/opt/vml/bin/python). "lines": it sees the lines alone, one pixel
wide, found at equal length in every picture (shape.py); "grey": the picture over the grey of its lines. Printed: the share of pairs (one real eye,
one drawn eye, both unseen) in which the real one got the higher number (0.5 = cannot tell, 1 = always)."""
import glob, json, os, sys, warnings
warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch
import torch.nn as nn, torch.nn.functional as F
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
torch.set_num_threads(int(os.environ.get("THREADS", "2"))); MODE = os.environ.get("MODE", "lines"); CACHE = "/dev/shm/d/real/cache"; os.makedirs(CACHE, exist_ok=True)


def look(path):
    """2 x 300 x 300: the drawing, and where it may be looked at (outside the dark middle)."""
    f = f"{CACHE}/{MODE}_{path.strip('/').replace('/', '_')}.{int(os.stat(path).st_mtime)}.npy"
    if os.path.exists(f): return np.load(f)
    a = np.asarray(Image.open(path).convert("L"), float); b = nd.zoom(a, 2, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(b, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * 5.0
    edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; sk, q = shape.lines_of(k, t, ~dark & (away > 450) & edge)
    if MODE == "lines": x = nd.gaussian_filter(sk.astype(float), 1.0)[:600, :600].reshape(300, 2, 300, 2).mean((1, 3)) * 4
    else: M = np.median(nd.gaussian_filter(b, 0.8)[sk & ~dark & (away > 450)]); x = a / M - 0.5
    o = np.stack([x, (~dark & edge).reshape(300, 2, 300, 2).mean((1, 3))]).astype(np.float32); np.save(f, o); return o


class Net(nn.Module):
    def __init__(self, w=24):
        super().__init__(); c = lambda a, b, k, s=1: nn.Sequential(nn.Conv2d(a, b, k, s, k // 2), nn.GroupNorm(8, b), nn.ReLU())
        self.f = nn.Sequential(c(1, w, 5), nn.MaxPool2d(2), c(w, 2 * w, 3), nn.MaxPool2d(2), c(2 * w, 2 * w, 3), nn.MaxPool2d(2), c(2 * w, 3 * w, 3)); self.h = nn.Linear(6 * w, 1); self.d = nn.Dropout(0.3)
    def forward(self, x): y = self.f(x); return self.h(self.d(torch.cat([y.mean((2, 3)), y.amax((2, 3))], 1)))[:, 0]


P = 112
def patches(X, who, n, g, least=0.6):
    out = []
    while len(out) < n:
        i = who[g.integers(len(who))]; r, c = g.integers(6, 294 - P, 2); a = X[i][:, r:r + P, c:c + P]
        if a[1].mean() < least: continue
        x = a[0]
        if g.random() < 0.5: x = x[::-1]
        if g.random() < 0.5: x = x[:, ::-1]
        if MODE == "lines" and g.random() < 0.5: x = x.T
        out.append(x.copy())
    return torch.from_numpy(np.stack(out)[:, None])


def taught(X, real, fake, steps, seed):
    g = np.random.default_rng(seed); torch.manual_seed(seed); net = Net(); opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=0.02); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 4e-3, total_steps=steps)
    y = torch.cat([torch.ones(24), torch.zeros(24)]); net.train()
    for s in range(steps):
        x = torch.cat([patches(X, real, 24, g), patches(X, fake, 24, g)]); loss = F.binary_cross_entropy_with_logits(net(x), y * 0.9 + 0.05); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    return net.eval()


def judged(net, X, who):
    out = []
    with torch.no_grad():
        for i in who:
            a = X[i]; z = [a[0, r:r + P, c:c + P] for r in range(6, 294 - P + 1, 44) for c in range(6, 294 - P + 1, 44) if a[1, r:r + P, c:c + P].mean() >= 0.6]; out.append(float(net(torch.from_numpy(np.stack(z)[:, None])).mean()))
    return np.array(out)


def auc(r, f): d = r[:, None] - f[None]; return float((d > 0).mean() + 0.5 * (d == 0).mean())


if __name__ == "__main__":
    fam = {}
    for a in sys.argv[1:]:
        name, rest = a.split("=", 1); pattern, _, keys = rest.partition(":"); h, t = pattern.split("*"); keys = keys.split(",") if keys else sorted(p[len(h):len(p) - len(t)] for p in glob.glob(pattern)); fam[name] = [(k, pattern.replace("*", k)) for k in keys if k.isalnum()]
    with Pool(2) as pool: X = {n: pool.map(look, [p for _, p in v]) for n, v in fam.items()}
    folds, steps, seeds = (int(os.environ.get(n, d)) for n, d in (("FOLDS", 4), ("STEPS", 500), ("SEEDS", 1))); R = X["real"]; out = {}
    for n in fam:
        if n == "real": continue
        Z = R + X[n]; eyes = [k for k, _ in fam[n]]; one = sorted(set(eyes)); got_r, got_f = np.zeros((seeds, len(R))), np.zeros((seeds, len(X[n])))
        for s in range(seeds):
            pr = np.random.default_rng(100 + s).permutation(len(R)) % folds; pf = np.random.default_rng(200 + s).permutation(len(one)) % folds; pf = np.array([pf[one.index(e)] for e in eyes])
            for k in range(folds):
                net = taught(Z, list(np.flatnonzero(pr != k)), list(len(R) + np.flatnonzero(pf != k)), steps, 1000 * s + k); a, b = judged(net, Z, np.flatnonzero(pr == k)), judged(net, Z, len(R) + np.flatnonzero(pf == k)); got_r[s, pr == k], got_f[s, pf == k] = a, b; out.setdefault(n, []).append(auc(a, b))
        print(f"{MODE} {n:6s} {len(one):3d} eyes: told apart {np.mean(out[n]):.3f} (folds {' '.join(f'{v:.2f}' for v in out[n])})", flush=True)
