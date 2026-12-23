"""How the lines of a picture wander: the displacement of every row against the mean of the rows k above and k below it, for k = 1 to 5, the part that
four quarters of the row have in common (px rms), along x and along y; for the prints and for the simulated with a walk planted."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from uneven import at_the_tissue, grey, reference
HERE = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/"
K = (1, 2, 3, 4, 5)


def common(p, k, parts=4):
    n = p.shape[0]
    mean = 0.5 * (p[: -2 * k] + p[2 * k :]); mid = p[k:-k]
    gx = np.gradient(mean, axis=1); gy = nd.gaussian_filter1d(p, 0.7, axis=0, order=1)[k:-k]
    r = mid - mean; w = n // parts; e = []
    for q in range(parts):
        s = slice(q * w + 2, (q + 1) * w - 2)
        a, b, c = (gx[:, s] ** 2).sum(1), (gy[:, s] ** 2).sum(1), (gx[:, s] * gy[:, s]).sum(1)
        u, v = (r[:, s] * gx[:, s]).sum(1), (r[:, s] * gy[:, s]).sum(1)
        det = a * b - c * c + 1e-6
        e.append(np.stack([-(b * u - c * v) / det, -(a * v - c * u) / det]))
    e = np.array(e); out = []
    for d in (0, 1):
        z = e[:, d] - e[:, d].mean(1, keepdims=True); lim = 3 * 1.48 * np.median(np.abs(z)); z = np.clip(z, -lim, lim)
        c = np.cov(z); off = c[~np.eye(parts, dtype=bool)].mean(); out.append(np.sign(off) * np.sqrt(abs(off)))
    return out


def walk(seed, step, back):
    g = np.random.default_rng(seed).standard_normal(300) * step; d = np.zeros(300)
    for i in range(1, 300):
        d[i] = (1.0 - back) * d[i - 1] + g[i]
    return d - d.mean()


def planted(p, seed, step, back, step_y=None):
    y, x = np.mgrid[0:300, 0:300].astype(float)
    return nd.map_coordinates(p, [y + walk(seed + 50, step if step_y is None else step_y, back)[:, None], x + walk(seed, step, back)[:, None]], order=3, mode="nearest")


def tis(path): return at_the_tissue(grey(path), reference).astype(float)


def show(name, ps):
    a = np.array([[common(p, k) for k in K] for p in ps])  # pictures, K, 2
    v = np.sign(a) * a**2; m = v.mean(0); m = np.sign(m) * np.sqrt(np.abs(m))
    print(f"{name:26s} x: " + " ".join(f"{q:6.3f}" for q in m[:, 0]) + "  | y: " + " ".join(f"{q:6.3f}" for q in m[:, 1]), flush=True)


if __name__ == "__main__":
    real = {"sacconi": "look10_reader_kit/real/real_1.png", "singer": "look10_reader_kit/real/real_2.png", "zheng": "controls_19/zheng.png", "terheyden": "controls_19/terheyden.png", "kawai": "controls_19/kawai_234um_scale.png"}
    r = {n: tis(HERE + q) for n, q in real.items()}
    print("rows apart:                    " + " ".join(f"{k:6d}" for k in K))
    for n, p in r.items():
        show(n, [p])
    show("the first four", [r[n] for n in ("sacconi", "singer", "zheng", "terheyden")]); show("their columns", [r[n].T for n in ("sacconi", "singer", "zheng", "terheyden")])
    e = [tis(HERE + f"tiles/port/w9/e{k}_print.png") for k in (6001, 11, 12, 2003, 2004, 2005, 2006, 2007, 2008)]
    show("simulated, nine", e)
    for step, back in ((0.05, 0.02), (0.08, 0.02), (0.12, 0.02), (0.2, 0.02), (0.12, 0.2), (0.2, 0.2), (0.2, 0.5)):
        show(f"walk {step} back {back}", [planted(p, 7 * i, step, back) for i, p in enumerate(e)])
