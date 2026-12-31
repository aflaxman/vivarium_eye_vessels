"""patchwork.py layouts OUT UM DIR,DIR,... EYES : for every eye and scan (pk_EYE_SCAN_deep.png in every DIR, the same eye, scan and camera numbers, other vessels of the deep layer) one picture put together from them in patches of about UM um: at a place the picture whose own smooth random number is greatest, with a soft seam of about 100 um.
patchwork.py eyes OUT UM DIR EYES MIDDLE_UM : the outer field of every picture put together in patches from the pictures of the OTHER eyes of DIR (six drawn for it), its own dark middle and what lies within MIDDLE_UM of the rim kept.
patchwork.py saved OUT UM COUNT SEED : the same with saved scans (stays on the machine). env SOFT=share,um,sigma: afterwards softened in patches as patch_sharp.py does (power 2), by the name of the file."""
import glob, os, sys, zlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.special import ndtr
sys.path[:0] = ["SCRATCH/tools_real"]
S = "SCRATCH"; AGAIN = ("good062", "good074", "good077", "good053", "good068"); PX = 10.0
load = lambda f: np.asarray(Image.open(f).convert("L"), float)


def weights(rng, n, um, size, seam=100.0):
    g = np.array([nd.gaussian_filter(rng.standard_normal((size + 80, size + 80)), um / 2.355 / PX)[40:-40, 40:-40] for _ in range(n)]); g = (g - g.mean((1, 2), keepdims=True)) / g.std((1, 2), keepdims=True)
    slope = np.sqrt((np.gradient(g, axis=1) ** 2 + np.gradient(g, axis=2) ** 2).mean()) / PX; e = np.exp(np.minimum(4.0 / (slope * seam) * (g - g.max(0)), 0)); return e / e.sum(0)


def inside(a):
    """How far a place lies outside the dark middle (um), 0 within it"""
    f = (nd.gaussian_filter(a, .7) - nd.gaussian_filter(a, 2.8)) ** 2; c = np.sqrt(nd.gaussian_filter(f, 6)); y, x = np.mgrid[:a.shape[0], :a.shape[1]]; r = np.hypot(x - a.shape[1] / 2, y - a.shape[0] / 2) * PX; far = (r > 1000) & (r < 1450); m = c < .5 * np.median(c[far]); lab, n = nd.label(m); k = lab[140:160, 140:160]; k = k[k > 0]
    m = nd.binary_fill_holes(lab == np.bincount(k).argmax()) if len(k) else r < 350; return nd.distance_transform_edt(~m) * PX


def soft(a, name):
    if not os.environ.get("SOFT"): return a
    most, um, sigma = map(float, os.environ["SOFT"].split(",")); rng = np.random.default_rng([zlib.crc32(name.encode()), 77]); n = nd.gaussian_filter(rng.standard_normal(a.shape), um / 2.355 / PX, mode="wrap"); w = most * ndtr(n / n.std()) ** 2; return (1 - w) * a + w * nd.gaussian_filter(a, sigma / PX, mode="reflect")


def save(a, out, name): Image.fromarray(np.clip(np.rint(soft(a, name)), 0, 255).astype(np.uint8)).save(f"{out}/{name}")


def outer(own, others, rng, um, middle):
    w = weights(rng, len(others), um, own.shape[0]); m = (w * np.array(others)).sum(0); d = inside(own); u = np.clip((d - middle) / 120.0, 0, 1); u = u * u * (3 - 2 * u)
    clear = np.min([inside(o) for o in others], 0); return (1 - u) * own + u * m, float((clear[d > middle + 120] <= 0).mean())


if __name__ == "__main__":
    what, out, um = sys.argv[1], sys.argv[2], float(sys.argv[3]); os.makedirs(out, exist_ok=True)
    if what == "layouts":
        dirs, eyes = sys.argv[4].split(","), sys.argv[5].split(",")
        for e in eyes:
            for q in (0, 1): rng = np.random.default_rng([int(e), q, 31]); a = np.array([load(f"{d}/pk_{e}_{q}_deep.png") for d in dirs]); w = weights(rng, len(dirs), um, a.shape[1]); save((w * a).sum(0), out, f"pk_{e}_{q}_deep.png")
        print(len(eyes) * 2, "pictures of", len(dirs), "layouts")
    elif what == "eyes":
        d, eyes, middle = sys.argv[4], sys.argv[5].split(","), float(sys.argv[6]); left = []
        for e in eyes:
            for q in (0, 1): rng = np.random.default_rng([int(e), q, 32]); pick = rng.permutation([(k, s) for k in eyes if k != e for s in (0, 1)])[:6]; m, bad = outer(load(f"{d}/pk_{e}_{q}_deep.png"), [load(f"{d}/pk_{k}_{s}_deep.png") for k, s in pick], rng, um, middle); left.append(bad); save(m, out, f"pk_{e}_{q}_deep.png")
        print(len(left), "pictures; share of the outer field where one of the six is dark middle:", round(float(np.mean(left)), 3))
    else:
        count, seed = int(sys.argv[4]), int(sys.argv[5]); rng = np.random.default_rng([seed, 33]); names = [os.path.basename(f)[:7] for f in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png")) if not any(k in f for k in AGAIN)]; use = rng.permutation(names)[:int(os.environ.get("SOURCES", max(count + 6, 24)))].tolist(); full = {n: load(f"{S}/real/aroma_open/{n}_deep.png") for n in use}
        for i in range(count): own = use[i % len(use)]; pick = rng.permutation([n for n in use if n != own])[:6]; m, bad = outer(full[own], [full[n] for n in pick], rng, um, 150.0); save(m, out, f"pk_{900 + i // 2}_{i % 2}_deep.png")
        open(out + "/sources.txt", "w").write(",".join(use)); print(count, "pictures from", len(use), "saved scans")
