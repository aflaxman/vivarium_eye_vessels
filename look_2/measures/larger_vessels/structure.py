"""The larger vessels of a field without its beds: built in half a minute, traced on a grid as the pictures are (vessels from a lumen on), and counted by the same rules.
python structure.py SETTINGS.json EYE,EYE,... OUTFOLDER WORKER WORKERS   (SETTINGS: name -> parameters of the beds)"""
import sys, os, json, time, gc
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_e")
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
sys.path[:0] = [L, "/dev/shm/look2"]; sys.path.insert(0, os.environ["LOOK2_SRC"])
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from skimage.draw import line as pixels
from skimage.morphology import skeletonize
from check14 import any_eye
from vivarium_eye_vessels.retina import capillaries
from importlib import import_module
eddies = import_module('eddies') if os.environ['LOOK2_SRC'].endswith('src_e') else None
assert capillaries.__file__.startswith(os.environ["LOOK2_SRC"]), capillaries.__file__
UM = 5.0
PRINTS = None


def drawn_field(state, nodes, params, side=3.0):
    b = capillaries._begin(state, nodes, (0.0, 0.0), side, {"side_trees": 1, **params}, None, None, False, None)
    for step in capillaries._STEPS[:4]: b = step(b)
    return b


def pieces(b):
    g = b.graph; e = lambda n: np.asarray(getattr(g, n))
    x, y = np.asarray(g.x)[: g.nodes] if hasattr(g, "nodes") and np.ndim(g.nodes) == 0 else np.asarray(g.x), None
    return g


def traced(x, y, a, b, lum, kind, least=13.5, side=3.0):
    n = int(side * 1000 / UM); s = np.zeros((n, n), bool); k = lum >= least; px = lambda q: np.round((q + side / 2) * 1000 / UM - 0.5).astype(int); py = lambda q: np.round((side / 2 - q) * 1000 / UM - 0.5).astype(int)
    for i, j in zip(a[k], b[k]):
        r, c = pixels(py(y[i]), px(x[i]), py(y[j]), px(x[j])); ok = (r >= 0) & (r < n) & (c >= 0) & (c < n); s[r[ok], c[ok]] = True
    return skeletonize(nd.binary_dilation(s, iterations=2))


def counted(s, way_at, m):
    """The numbers of larger.numbers and ways.ways on a skeleton; way_at gives the direction at pixels."""
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; joint = s & (nb >= 3); _, joints = nd.label(joint, np.ones((3, 3))); ends = s & (nb == 1); yy, xx = np.nonzero(ends); inside = np.minimum(np.minimum(yy, xx), np.minimum(s.shape[0] - 1 - yy, s.shape[1] - 1 - xx)) > 8
    length = s.sum() * UM * 1.12 / 1000.0; holes = nd.label(~s)[1] - 1; cy, cx = nd.center_of_mass(m); ys, xs = np.nonzero(s); out, at, t = np.hypot(ys - cy, xs - cx) * UM, np.arctan2(ys - cy, xs - cx), way_at[ys, xs]; away = nd.distance_transform_edt(~m) * UM; dist = nd.distance_transform_edt(~s) * UM; d = dist[away > 100]; side = np.abs(np.cos(at)) > np.sqrt(0.5); v = [length / 9.0, inside.sum() / length, joints / length, holes, d.mean(), d.std() / d.mean()]
    for lo, hi in ((400, 900), (900, 1500)):
        for w in (side, ~side):
            k = w & (out > lo) & (out < hi); v += [float(np.cos(2 * t[k]).mean()), float(np.cos(2 * (t[k] - at[k])).mean()), int(k.sum()) * UM * 1.12 / 1000] if k.any() else [np.nan, np.nan, 0.0]
    return v


NAMES = ["mm a mm2", "ends a mm", "joints a mm", "closed", "way to one", "sd/mean"] + [f"{q} {w} {r}" for r in ("near", "far") for w in ("beside", "above") for q in ("cos2 way", "cos2 radius", "mm")]


def ways_of(s, sigma=6.0):
    """The direction of a skeleton at its pixels, over about 60 um: the longer axis of the pixels about it."""
    p = s.astype(float); yy, xx = np.mgrid[: s.shape[0], : s.shape[1]].astype(float); g = lambda q: nd.gaussian_filter(q, sigma); w = np.maximum(g(p), 1e-9); mx, my = g(p * xx) / w, g(p * yy) / w; cxx, cyy, cxy = g(p * xx * xx) / w - mx**2, g(p * yy * yy) / w - my**2, g(p * xx * yy) / w - mx * my; return 0.5 * np.arctan2(2 * cxy, cxx - cyy)


def trials(x):
    eddies.NUMBERS.update({k: 0.0 for k in ("sides", "others")}); eddies.KEEP.update(beside=x.get("k:beside", 0.0)); eddies.side_trees._TRIAL_OUTER = x.get("t:outer", 0.0); eddies.NUMBERS.update({k[2:]: v for k, v in x.items() if k.startswith("e:")})


if __name__ == "__main__":
    settings = json.loads(Path(sys.argv[1]).read_text()); eyes = sys.argv[2].split(","); out = Path(sys.argv[3]); out.mkdir(exist_ok=True); worker, workers = int(sys.argv[4]), int(sys.argv[5]); jobs = [(n, e) for e in eyes for n in settings]
    for i, (n, e) in enumerate(jobs):
        if i % workers != worker or (out / f"{n}_{e}.json").exists(): continue
        began = time.time(); state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.0, 3.0)}}
        x = settings[n]; eddies and trials(x); b = drawn_field(state, nodes, {**{k: v for k, v in x.items() if k[:2] not in ('e:', 'k:', 't:')}, 'halo': 1.5}); g = b.graph; np.savez_compressed(out / f"{n}_{e}.npz", x=np.asarray(g.x), y=np.asarray(g.y), a=np.asarray(g.a), b=np.asarray(g.b), lum=2000 * np.asarray(g.radius), kind=np.asarray(g.kind), role=np.asarray(g.role), outline=np.asarray(b.fields.outline)); print(n, e, round(time.time() - began), "s", flush=True); (out / f"{n}_{e}.json").write_text("{}"); del b; gc.collect()
