"""Which simple change of a finished picture brings its second order numbers to those of the prints? Each change, then the spectrum of a print."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from uneven import at_the_tissue, grey, reference
from scatter8 import GROUPS, scatter, targets8
from specmatch import spectrum
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/"
T = [R + "look10_reader_kit/real/real_1.png", R + "look10_reader_kit/real/real_2.png", R + "controls_19/terheyden.png", R + "controls_19/zheng.png"]
WANT = [spectrum(at_the_tissue(grey(t), reference).astype(float)) for t in T]
f = WANT[0][0]; want = np.exp(np.mean([np.log(w[1]) for w in WANT], axis=0))
names, mean, sd = targets8()
k = np.fft.fftfreq(300); fy, fx = np.meshgrid(k, k, indexing="ij"); r = np.hypot(fx, fy)


def tis(q):
    return at_the_tissue(np.clip(np.round(q), 0, 255).astype(np.uint8), reference).astype(float)


def match(p):
    for _ in range(3):
        g, have = spectrum(p)
        gain = np.clip(nd.gaussian_filter1d(0.5 * np.log(want / have), 1.0), -0.9, 0.9)
        H = np.exp(np.interp(r, f, gain)); H[0, 0] = 1.0
        p = tis(np.fft.ifft2(np.fft.fft2(p) * H).real)
    return p


def field(seed, s):
    d = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((300, 300)), s, mode="wrap"); return d / d.std()


def add(p, seed, g, s): return p + g * 60 * field(seed, s)
def times(p, seed, g, s): return p * np.exp(g * field(seed, s) - 0.5 * g * g)
def warp(p, seed, g, s):
    a, b = field(seed, s) * g, field(seed + 1, s) * g
    y, x = np.mgrid[0:300, 0:300].astype(float); return nd.map_coordinates(p, [y + a, x + b], order=3, mode="nearest")
def gamma(p, seed, g, s): return 255 * (p / 255) ** g


from jitter2 import planted, walk


def smooth_walk(seed, step, s):
    """A walk whose steps are correlated over s rows (rms of a step: step)."""
    g = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(300), s, mode="wrap") if s > 0 else np.random.default_rng(seed).standard_normal(300)
    d = np.cumsum(g / g.std() * step); d = d - nd.gaussian_filter1d(d, 40, mode="nearest"); return d


def walked(p, seed, g, s):
    y, x = np.mgrid[0:300, 0:300].astype(float)
    return nd.map_coordinates(p, [y + smooth_walk(seed + 50, g, s)[:, None], x + smooth_walk(seed, g, s)[:, None]], order=3, mode="nearest")


def walked_whole(p, seed, g, s):
    """The same in steps of a quarter of a pixel, as the instrument reads its fine grid."""
    y, x = np.mgrid[0:300, 0:300].astype(float); q = lambda v: np.round(4 * v) / 4
    return nd.map_coordinates(p, [y + q(smooth_walk(seed + 50, g, s))[:, None], x + q(smooth_walk(seed, g, s))[:, None]], order=3, mode="nearest")


OPS = {"none": None, **{f"walk {g} s{s}": (walked, g, s) for g, s in ((0.1, 0), (0.15, 0), (0.1, 1.0), (0.15, 1.0), (0.2, 1.0), (0.3, 1.0), (0.2, 2.0))}, "walk .1 whole": (walked_whole, 0.1, 0), "walk .15 s1 whole": (walked_whole, 0.15, 1.0)}
key = [names.index(n) for n in ("3.0 by 6.0 turn 45", "3.0 by 6.0 turn 67", "3.0 by 6.0 turn 90", "3.0 by 9.0 turn 67", "3.0 by 9.0 turn 90", "4.2 by 9.0 turn 67", "4.2 by 14.0 turn 90", "6.0 by 9.0 turn 67", "6.0 by 14.0 turn 90", "uneven 3.0", "uneven 6.0")]
print(f"{'':16s} " + " ".join(f"{g[3:]:>6s}" for g in GROUPS) + " | " + " ".join(f"{names[i].replace(' by ', '/').replace(' turn ', '@').replace('.0', ''):>7s}" for i in key))
eyes = [at_the_tissue(grey(f"w9/e{e}_print.png"), reference).astype(float) for e in sys.argv[1].split(",")]
for n, op in OPS.items():
    z = []
    for i, p in enumerate(eyes):
        q = p if op is None else tis(op[0](p, 100 + i, op[1], op[2]))
        z.append((scatter(match(q) / 255.0)[0] - mean) / sd)
    a = np.mean(z, axis=0)
    print(f"{n:16s} " + " ".join(f"{np.mean([np.sqrt(np.mean(np.clip(v[s], -8, 8) ** 2)) for v in z]):6.2f}" for s in GROUPS.values()) + " | " + " ".join(f"{a[i]:7.1f}" for i in key), flush=True)
