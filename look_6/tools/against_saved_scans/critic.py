"""critic.py NAME=PATTERN[:KEYS] ... real=PATTERN  (env MODE=lines|grey, SEES=16,40,90 (how far one answer looks, in pixels of 10 um), FOLDS, STEPS, THREADS, OUT) : a small network is taught, on some eyes, the
drawing of real scans against that of ALL drawn families together (each family as often as the others; an eye is in the same part in every family), and asked on the eyes it has not seen. It answers at every place from what lies within SEES of
it, and a picture's number is the mean over its places outside the dark middle. Printed for every family: the share of pairs (real eye, drawn eye) in which the real one got the higher number, and how far the family's mean lies
below that of the real ones, in standard deviations of the real ones. Lower numbers = nearer to the real scans for this critic (no judge of beauty: D66 holds)."""
import glob, json, os, sys, warnings
warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch
import torch.nn as nn, torch.nn.functional as F
from multiprocessing import Pool
torch.set_num_threads(int(os.environ.get("THREADS", "2")))
import tell
W = 20


class Bag(nn.Module):
    """No answer reaches farther than `sees` pixels; the answers are averaged over the places that count."""
    def __init__(self, sees):
        super().__init__(); layers, ch, reach, step = [], 1, 1, 1
        for w, k, s in ((W, 5, 1), (W, 3, 1), (2 * W, 3, 2), (2 * W, 3, 1), (3 * W, 3, 2), (3 * W, 3, 1), (4 * W, 3, 2), (4 * W, 3, 1), (4 * W, 3, 1)):
            if reach + (k - 1) * step > sees: break
            layers += [nn.Conv2d(ch, w, k, s, k // 2, padding_mode="reflect"), nn.GroupNorm(4, w), nn.ReLU()]; reach += (k - 1) * step; step *= s; ch = w
        self.f = nn.Sequential(*layers); self.d = nn.Dropout2d(0.2); self.h = nn.Conv2d(ch, 1, 1); self.reach, self.step = reach, step
    def at(self, x): return self.h(self.d(self.f(x)))[:, 0]
    def forward(self, x, m): y = self.at(x); m = F.adaptive_avg_pool2d(m[:, None], y.shape[-2:])[:, 0]; return (y * m).sum((1, 2)) / m.sum((1, 2)).clamp(min=1e-3)


def batch(X, groups, n, g, P=112):
    xs, ms = [], []
    while len(xs) < n:
        who = groups[g.integers(len(groups))]; a = X[who[g.integers(len(who))]]; r, c = g.integers(2, 298 - P, 2); a = a[:, r:r + P, c:c + P]
        if a[1].mean() < 0.5: continue
        if g.random() < 0.5: a = a[:, ::-1]
        if g.random() < 0.5: a = a[:, :, ::-1]
        xs.append(a[0].copy()); ms.append(a[1].copy())
    return torch.from_numpy(np.stack(xs)[:, None]), torch.from_numpy(np.stack(ms))


def taught(X, real, fakes, steps, seed, sees):
    g = np.random.default_rng(seed); torch.manual_seed(seed); net = Bag(sees); opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=0.02); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 4e-3, total_steps=steps); y = torch.cat([torch.ones(16), torch.zeros(16)])
    for s in range(steps):
        a, m = batch(X, [real], 16, g); b, k = batch(X, fakes, 16, g); loss = F.binary_cross_entropy_with_logits(net(torch.cat([a, b]), torch.cat([m, k])), y * 0.9 + 0.05); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    return net.eval()


def judged(net, X, who):
    with torch.no_grad(): return np.array([float(net(torch.from_numpy(X[i][None, :1].copy()), torch.from_numpy(X[i][1:2].copy()))) for i in who])


if __name__ == "__main__":
    fam = {}
    for a in sys.argv[1:]:
        name, rest = a.split("=", 1); pattern, _, keys = rest.partition(":"); h, t = pattern.split("*"); keys = keys.split(",") if keys else sorted(p[len(h):len(p) - len(t)] for p in glob.glob(pattern)); fam[name] = [(k, pattern.replace("*", k)) for k in keys if k.isalnum()]
    with Pool(int(os.environ.get("JOBS", "2"))) as pool: got = {n: pool.map(tell.look, [p for _, p in v]) for n, v in fam.items()}
    folds, steps = int(os.environ.get("FOLDS", 4)), int(os.environ.get("STEPS", 400)); names = [n for n in fam if n != "real"]; X, where = [], {}
    for n in ["real"] + names: where[n] = np.arange(len(X), len(X) + len(got[n])); X += got[n]
    eyes = sorted({k for n in names for k, _ in fam[n]}); part = dict(zip(eyes, np.random.default_rng(5).permutation(len(eyes)) % folds)); pr = np.random.default_rng(6).permutation(len(where["real"])) % folds; keep = {}
    twins = [i for i, (k, _) in enumerate(fam["real"]) if k in ("good020", "good062")]
    if len(twins) == 2: pr[twins[1]] = pr[twins[0]]
    for sees in [int(v) for v in os.environ.get("SEES", "16,40,90").split(",")]:
        num = np.full(len(X), np.nan)
        for k in range(folds):
            tr = [where["real"][i] for i in np.flatnonzero(pr != k)]; fk = [[where[n][i] for i, (e, _) in enumerate(fam[n]) if part[e] != k] for n in names]; net = taught(X, tr, [v for v in fk if v], steps, 10 * sees + k, sees); te = [i for i in range(len(X)) if i not in set(tr) and not any(i in v for v in fk)]; z = judged(net, X, te); r = z[np.isin(te, where["real"])]; num[te] = (z - r.mean()) / r.std()
        r = num[where["real"]]; keep[sees] = {n: num[where[n]].tolist() for n in where}; print(f"{os.environ.get('MODE', 'lines')} sees {net.reach * 10:4d} um: " + "  ".join(f"{n} {tell.auc(r, num[where[n]]):.2f} {num[where[n]].mean():+.1f}" for n in names), flush=True)
    if os.environ.get("OUT"): json.dump(keep, open(os.environ["OUT"], "w"))
