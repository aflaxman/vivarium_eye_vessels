"""all_stats.py OUT.npz PATTERN [BLUR_DESIGN.json] : every number that I measure on a deep picture of 3 mm, for all pictures of PATTERN: texture (texture.py, the mean of four pieces), evenness.py, shape.py, stars.py, sharp_patches.py. OUT: files, names, v (pictures, numbers).
With BLUR_DESIGN (respond_layout.py) the pictures r_RUN_SCAN_deep.png whose sign of "cam blur" is +1 get a sharpness that changes from place to place first (patch_sharp.py: .5, 600 um, 8 um, power 2). Pictures that OUT holds already are not measured again. env JOBS."""
import glob, json, os, sys, tempfile, zlib
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from scipy.special import ndtr
import texture, evenness, shape, stars, sharp_patches
BLUR = (0.5, 600.0, 8.0, 2.0)


def blurred(f, most=BLUR[0], um=BLUR[1], sigma=BLUR[2], power=BLUR[3]):
    a = np.asarray(Image.open(f), float); u = 3000.0 / a.shape[0]; rng = np.random.default_rng([zlib.crc32(os.path.basename(f).encode()), 77]); n = nd.gaussian_filter(rng.standard_normal(a.shape), um / 2.355 / u, mode="wrap"); w = most * ndtr(n / n.std()) ** power
    return np.clip(np.rint((1 - w) * a + w * nd.gaussian_filter(a, sigma / u, mode="reflect")), 0, 255).astype(np.uint8)


def one(job):
    f, blur = job; g = f
    if blur: g = f"/dev/shm/d/fit/blur_{os.getpid()}.png"; Image.fromarray(blurred(f)).save(g)
    n, t = texture.one(g); names, v = ["tex " + str(k) for k in n], list(t.mean(0))
    for tag, o in (("even", evenness.one(g)), ("sharp", sharp_patches.read(g))): names += [f"{tag} {k}" for k in o]; v += list(o.values())
    shape.LENGTH = 13.0; o = shape.one(("x", "x", g))[2]; names += ["shape " + k for k in o]; v += list(o.values()); o = stars.one(("x", g))[2]; names += ["stars " + k for k in o]; v += list(o.values())
    return names, np.array([float(x) if np.isscalar(x) else np.nan for x in v])


if __name__ == "__main__":
    out, pattern = sys.argv[1:3]; files = sorted(glob.glob(pattern)); sign = {}
    if len(sys.argv) > 3: d = json.load(open(sys.argv[3])); k = d["names"].index("cam blur"); sign = {(r, q): d["signs"][r][k] * (1 - 2 * q) for r in range(len(d["signs"])) for q in (0, 1)}
    old = np.load(out, allow_pickle=True) if os.path.exists(out) else None; have = dict(zip(old["files"].tolist(), old["v"])) if old is not None else {}; todo = [f for f in files if f not in have]
    key = lambda f: tuple(int(x) for x in os.path.basename(f).split("_")[1:3]) if sign else None
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: got = pool.map(one, [(f, bool(sign) and sign[key(f)] > 0) for f in todo], chunksize=2)
    if got: names = max((g[0] for g in got), key=len)
    else: names = old["names"].tolist()
    for f, (n, v) in zip(todo, got): d = dict(zip(n, v)); have[f] = np.array([d.get(k, np.nan) for k in names])
    np.savez(out, files=np.array(files), names=np.array(names), v=np.array([have[f] for f in files])); print(len(files), "pictures", len(names), "numbers", int(np.isnan(np.array([have[f] for f in files])).sum()), "missing")
