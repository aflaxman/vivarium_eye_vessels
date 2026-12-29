"""critic.py : a small convolutional net that learns to tell saved real scans from simulated ones, as a yardstick of my own for versions (no result of it goes into a document).

critic.py train OUT.pt FOLD/FOLDS LAYER REAL_PATTERN SIM_PATTERN[,SIM_PATTERN...][;GROUP...] [STEPS]   # leaves out the real and the simulated eyes whose number is FOLD modulo FOLDS
critic.py score OUT.json LAYER NAME=PATTERN ... -- MODEL.pt ...                                # mean realness (logit) of every picture by region: middle, rim (0 to 0.3 mm), far; a real eye by the models that did not see it

A picture is 300 x 300 grey. Before the net sees it, it is divided by the median of its bright half; in training it is flipped, blurred by 0.3 to 1 px, and its gain, gamma and black are varied, so that no level of grey tells the two apart."""
import glob, json, os, re, sys, time, warnings
import numpy as np
warnings.filterwarnings("ignore")
import torch
from torch import nn
from PIL import Image
from scipy import ndimage as nd
torch.set_num_threads(int(os.environ.get("THREADS", "1"))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
eye = lambda f: int(re.findall(r"(\d{3})", os.path.basename(f))[0])
def load(f):
    a = np.asarray(Image.open(f).convert("L"), np.float32) / 255.0; return a / max(np.median(a[a > np.median(a)]), 1e-3)
BLUR = tuple(float(v) for v in os.environ.get("BLUR", "1.0,1.5").split(",")); GRAIN = float(os.environ.get("GRAIN", "0.05"))  # the blur (px) and the white noise put on a picture hide what no eye sees
class Net(nn.Module):
    """Seven layers of 3 x 3; the map of realness is averaged over the patch."""
    def __init__(s, w=16):
        super().__init__(); c = lambda i, o: nn.Sequential(nn.Conv2d(i, o, 3, 1, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU())
        s.body = nn.Sequential(c(1, w), c(w, w), nn.MaxPool2d(2), c(w, 2 * w), c(2 * w, 2 * w), nn.MaxPool2d(2), c(2 * w, 4 * w), nn.MaxPool2d(2), c(4 * w, 4 * w)); s.drop = nn.Dropout(0.2); s.out = nn.Linear(4 * w, 1)
    def forward(s, x): return s.out(s.drop(s.body(x - 0.6).mean((2, 3))))[:, 0]
    def map(s, x): return s.out(s.body(x - 0.6).permute(0, 2, 3, 1))[..., 0]
def varied(a, g):
    if g.random() < .5: a = a[::-1]
    if g.random() < .5: a = a[:, ::-1]
    a = nd.gaussian_filter(a, g.uniform(*BLUR)); a = np.clip(a * g.uniform(.85, 1.18) - g.uniform(-.03, .05), 0, 3); return a ** g.uniform(.85, 1.18) + GRAIN * g.normal(size=a.shape)
if sys.argv[1] == "train":
    out, fold, layer, real, sim = sys.argv[2:7]; epochs = int(sys.argv[7]) if len(sys.argv) > 7 else 300; k, n = (int(v) for v in fold.split("/")); torch.manual_seed(k); g = np.random.default_rng([5, k])
    R = [f for f in sorted(glob.glob(real)) if eye(f) % n != k and eye(f) != 62]; Q = [[f for p in group.split(",") for f in sorted(glob.glob(p)) if eye(f) % n != k] for group in sim.split(";")]; A, B = [load(f) for f in R], [[load(f) for f in q] for q in Q if q]; print(len(A), "real", [len(b) for b in B], "simulated, each group alike likely", flush=True)
    net = Net(); steps = epochs; m, size = 10, 128; opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-2); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 4e-3, total_steps=steps); t = time.time(); ls, hit = [], []
    def batch(P):
        o = []
        for q in range(m): one = P if P is A else P[g.integers(len(P))]; a = varied(one[g.integers(len(one))], g); i0, j0 = g.integers(6, 294 - size, size=2); o.append(a[i0:i0 + size, j0:j0 + size])
        return np.stack(o)
    for i in range(steps):
        x = torch.from_numpy(np.concatenate([batch(A), batch(B)])[:, None].astype(np.float32).copy()); y = torch.cat([torch.ones(m), torch.zeros(m)]); z = net(x); loss = nn.functional.binary_cross_entropy_with_logits(z, .9 * y + .05); opt.zero_grad(); loss.backward(); opt.step(); sch.step(); ls.append(loss.item()); hit.append(((z > 0) == (y > 0)).float().mean().item())
        if (i + 1) % 25 == 0: print(i + 1, steps, "loss", round(np.mean(ls[-25:]), 3), "right", round(np.mean(hit[-25:]), 3), round(time.time() - t), "s", flush=True)
    torch.save({"net": net.state_dict(), "fold": (k, n), "layer": layer}, out)
else:
    import shape
    out, layer = sys.argv[2:4]; rest = sys.argv[4:]; i = rest.index("--"); models = []
    for f in rest[i + 1:]:
        d = torch.load(f); net = Net(); net.load_state_dict(d["net"]); net.eval(); models.append((d["fold"], net))
    res = json.load(open(out)) if os.path.exists(out) else {}
    for arg in rest[:i]:
        name, pattern = arg.split("=", 1); res.setdefault(name, {})
        for f in sorted(glob.glob(pattern)):
            e = eye(f)
            if name == "real" and e == 62 or str(e) in res[name]: continue
            a = nd.gaussian_filter(load(f), sum(BLUR) / 2); a = a + GRAIN * np.random.default_rng([e, 9]).normal(size=a.shape); use = [m for (k, n), m in models if e % n == k] or [m for _, m in models]
            with torch.no_grad(): z = np.mean([m.map(torch.from_numpy(a[None, None].astype(np.float32)))[0].numpy() for m in use], axis=0)
            up = nd.zoom(np.asarray(Image.open(f).convert("L"), float), shape.UP, order=1); mid = shape.middle_of(shape.ridges(up)[0])[::shape.UP, ::shape.UP]
            dist = nd.distance_transform_edt(~mid); far = dist > 30; rim = (dist > 0) & ~far
            q = lambda s: np.asarray(Image.fromarray(s.astype(np.float32)).resize(z.shape[::-1], Image.BOX)) > .5; v = {}
            for part, s in (("middle", mid), ("rim", rim), ("far", far)): w = q(s); v[part] = float(z[w].mean()) if w.any() else None
            v["all"] = float(z.mean()); res[name][str(e)] = v
        r = res[name]; print(f"{name:10s} {len(r):3d} " + "  ".join(f"{p} {np.median([x[p] for x in r.values() if x[p] is not None]):+6.2f}" for p in ("middle", "rim", "far", "all")), flush=True)
    json.dump(res, open(out, "w"))
