"""drawn_regions.py CAMERA.json STEPS.json SPREAD.json IN_PATTERN OUT EYES SCANS SHARE REGION [KEY] : as drawn_spread.py (every scan camera numbers of its own, SHARE of the spread), and within a scan they change from
region to region: MANY (4) drawings of the same scan (same motion, same speckle) with numbers moved by REGION times a draw of the same spread, laid together by smooth fields (UM, 600: their width; EDGE, 4: how sharp the
borders are). Only the deep picture is laid together. env as drawn_spread.py."""
import json, os, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial2"); os.environ["TREE"] = TREE; sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import pickle
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy import ndimage
import drawn_spread as D
import pack_render as P
from vivarium_eye_vessels.octa import randomise
MANY, UM, EDGE = int(os.environ.get("MANY", 4)), float(os.environ.get("UM", 600)), float(os.environ.get("EDGE", 4))


def draws(spread, key, share, seed):
    C = np.array(spread[key]); ev, V = np.linalg.eigh(C); rng = np.random.default_rng([seed, 4711]); return (V * np.sqrt(np.maximum(ev, 0))) @ np.clip(rng.standard_normal(len(spread["names"])), -2.2, 2.2) * share


def numbers_of(base, steps, spread, key, share, seed, region, k):
    """The numbers of region k: those of the scan, moved again."""
    names = spread["names"]; C = np.array(spread[key]); d = draws(spread, key, share, seed); ev, V = np.linalg.eigh(C)
    if region: d = d + (V * np.sqrt(np.maximum(ev, 0))) @ np.clip(np.random.default_rng([seed, 4712, k]).standard_normal(len(names)), -2.0, 2.0) * region
    n = json.loads(json.dumps(base))
    for name, by in zip(names, d):
        step, factor, *places = steps[name]
        for p in places:
            h, q = D.at(n, p); v = h[q] * float(np.exp(np.log1p(step) * by)) if factor else h[q] + step * by; h[q] = float(min(max(v, D.LEAST.get(p, 0.0)), D.MOST.get(p, np.inf)))
    both, own = map(float, os.environ["GROUND"].split(",")); sd = dict(zip(names, np.sqrt(np.diag(C)))); D_ = dict(zip(names, d)); black = float(os.environ.get("BLACK", 0.0676)); g = np.exp(both * D_["offset"] / sd["offset"]); n["noise.1.offset"] = black + (base["noise.1.offset"] - black) * float(g); n["noise.1.scale"] = base["noise.1.scale"] * float(g * np.exp(own * D_["scale"] / sd["scale"]))
    return n


def one(job):
    e, base, steps, spread, key, share, region, pattern, out, scans = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); kept = {}
    for q in range(scans):
        seed = e + 100000 * q; got = []
        for k in range(MANY if region else 1):
            numbers = numbers_of(base, steps, spread, key, share, seed, region, k); p = P.changed(P.presets.PRESETS["plex_3mm_export"], numbers); s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
            shot = P.acquire.acquire(s, seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep") if k == 0 else ("deep",)); got.append(shot.images["deep"].astype(float))
            if k == 0: Image.fromarray(shot.images["superficial"]).save(f"{out}/pk_{e}_{q}.png")
        n = got[0].shape[0]; rng = np.random.default_rng([seed, 4713]); f = [ndimage.gaussian_filter(rng.standard_normal((n, n)), UM / 2.355 / 10, mode="wrap") for _ in got]; w = np.exp(EDGE * np.array([v / v.std() for v in f])); w /= w.sum(0)
        Image.fromarray(np.clip(np.rint((w * np.array(got)).sum(0)), 0, 255).astype(np.uint8)).save(f"{out}/pk_{e}_{q}_deep.png")
    print(e, "done", flush=True); return kept


if __name__ == "__main__":
    camera, steps, spread, pattern, out, eyes, scans, share, region = sys.argv[1:10]; key = sys.argv[10] if len(sys.argv) > 10 else "cov"; os.makedirs(out, exist_ok=True); L = lambda f: json.load(open(f))
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for k in pool.imap(one, [(int(e), L(camera), L(steps), L(spread), key, float(share), float(region), pattern, out, int(scans)) for e in eyes.split(",")]): pass
