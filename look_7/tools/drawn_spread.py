"""drawn_spread.py CAMERA.json STEPS.json SPREAD.json IN_PATTERN OUT EYES SCANS [SHARE [KEY]] : scans of networks that are there, every scan with numbers of the camera of its own: CAMERA.json moved by a draw from the covariance KEY ("left", or "cov") of SPREAD.json (scan_numbers.py),
in the steps of STEPS.json (respond.py), the draw times SHARE (1), cut at 2.2 spreads -> OUT/pk_EYE_SCAN.png, pk_EYE_SCAN_deep.png and OUT/numbers.json. Motion is drawn as octa_dataset draws it, nothing else. The numbers that only the deep slab reads leave the superficial picture alone; gain, noise and beam change both. env: TREE, JOBS, GROUND=sd,sd (one factor on ground and noise, one on the noise alone)."""
import json, os, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import dataclasses, pickle
from multiprocessing import Pool
import numpy as np
from PIL import Image
import pack_render as P
from respond import at, scene_key
from vivarium_eye_vessels.octa import randomise
LEAST = {"beam_fwhm_um": 12.0, "smooth_px": 0.0, "speckle_below": 0.3, "acquire._SMOOTH_BELOW.0": 0.2, "acquire._SMOOTH_BELOW.1": 0.2}
MOST = {"uneven.capillaries.0": 1.0, "uneven.venules.0": 1.0, "uneven.patches.0": 1.0}  # shares of what a vessel carries


def numbers_of(base, steps, spread, key, share, seed):
    """The camera's numbers of one scan, and the draw in steps."""
    names = spread["names"]; C = np.array(spread[key]); ev, V = np.linalg.eigh(C); rng = np.random.default_rng([seed, 4711]); d = (V * np.sqrt(np.maximum(ev, 0))) @ np.clip(rng.standard_normal(len(names)), -2.2, 2.2) * share
    n = json.loads(json.dumps(base))
    for name, by in zip(names, d):
        step, factor, *places = steps[name]
        for p in places:
            h, k = at(n, p); v = h[k] * float(np.exp(np.log1p(step) * by)) if factor else h[k] + step * by; h[k] = float(min(max(v, LEAST.get(p, 0.0)), MOST.get(p, np.inf)))
    if os.environ.get("GROUND"):  # sd of the logarithm of one factor on the ground above the black of the display and on its noise, and of a second one on the noise alone; in the place of the draws of offset and scale (their normal numbers are kept)
        both, own = map(float, os.environ["GROUND"].split(",")); C_ = dict(zip(names, np.sqrt(np.diag(C)) * share)); D_ = dict(zip(names, d)); black = float(os.environ.get("BLACK", 0.0731)); g = np.exp(both * D_["offset"] / C_["offset"]); n["noise.1.offset"] = black + (base["noise.1.offset"] - black) * float(g); n["noise.1.scale"] = base["noise.1.scale"] * float(g * np.exp(own * D_["scale"] / C_["scale"]))
    return n, dict(zip(names, map(float, np.round(d, 3))))


def one(job):
    e, base, steps, spread, key, share, pattern, out, scans = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); kept = {}
    for q in range(scans):
        seed = e + 100000 * q; numbers, d = numbers_of(base, steps, spread, key, share, seed); p = P.changed(P.presets.PRESETS["plex_3mm_export"], numbers)
        s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); shot = P.acquire.acquire(s, seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep")); kept[f"{e}_{q}"] = {"draw": d, "numbers": numbers}
        for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(shot.images[slab]).save(f"{out}/pk_{e}_{q}{tail}.png")
    print(e, "done", flush=True); return kept


if __name__ == "__main__":
    camera, steps, spread, pattern, out, eyes, scans = sys.argv[1:8]; share = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0; key = sys.argv[9] if len(sys.argv) > 9 else "left"; os.makedirs(out, exist_ok=True); L = lambda f: json.load(open(f)); got = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for k in pool.imap(one, [(int(e), L(camera), L(steps), L(spread), key, share, pattern, out, int(scans)) for e in eyes.split(",")]): got.update(k)
    json.dump(got, open(out + "/numbers.json", "w"), indent=1)
