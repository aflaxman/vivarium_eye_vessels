"""fitted_scans.py ANSWER.json CAMERA.json STEPS.json NET_PATTERN OUT EYES SCANS [DRAWS_DIR|-] [SHARE] [REGIONAL] : scans of networks that are there, every scan with camera numbers of its own: CAMERA.json moved by d x step, d = offset + SHARE x a draw from the covariance of ANSWER.json (layout_answer2.py), given the layout numbers of the eye
where DRAWS_DIR/draw_EYE.json has them. "cam regional" is the regional sharpness inside the chain (most = .5 x d, or REGIONAL + .5 x (d - offset) where that is given; 600 um, 8 um, power 2). OUT/pk_EYE_SCAN{,_deep}.png, OUT/numbers.json. env TREE (a tree with Preset.regional), JOBS."""
import dataclasses, json, os, pickle, sys
S = "SCRATCH"; TREE = os.environ.setdefault("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
from multiprocessing import Pool
import numpy as np
from PIL import Image
import pack_render as P
from respond import at
from fitted_eyes import draw
from vivarium_eye_vessels.octa import randomise
assert P.presets.__file__.startswith(TREE), P.presets.__file__
LEAST = {"beam_fwhm_um": 12.0, "smooth_px": 0.0, "speckle_below": 0.3, "uneven.capillaries.0": 0.02, "uneven.venules.0": 0.02, "uneven.patches.0": 0.2}; MOST = {"uneven.capillaries.0": 1.0, "uneven.venules.0": 1.0, "uneven.patches.0": 1.0}


def numbers_of(base, steps, d, regional, off):
    n = json.loads(json.dumps(base))
    for name, (step, factor, *places) in steps.items():
        by = d["cam " + name]
        for p in places: h, k = at(n, p); v = h[k] * float(np.exp(np.log1p(step) * by)) if factor else h[k] + step * by; h[k] = float(min(max(v, LEAST.get(p, 0.0)), MOST.get(p, np.inf)))
    most = 0.5 * d["cam regional"] if regional is None else regional + 0.5 * (d["cam regional"] - off); n["regional"] = [float(np.clip(most, 0, 0.9)), 600.0, 8.0, 2.0]; return n


def one(job):
    e, answer, base, steps, pattern, out, scans, draws, share, regional = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); given = json.load(open(f"{draws}/draw_{e}.json"))["d"] if draws != "-" else None; kept = {}; off = answer["offset"][answer["names"].index("cam regional")]
    for q in range(scans):
        seed = e + 100000 * q; d = draw(answer, [seed, 4711], share, lambda n: n.startswith("cam "), given); numbers = numbers_of(base, steps, d, regional, off); p = P.changed(P.presets.PRESETS["plex_3mm_export"], numbers)
        s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); shot = P.acquire.acquire(s, seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep")); kept[f"{e}_{q}"] = {"d": d, "numbers": numbers}
        for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(shot.images[slab]).save(f"{out}/pk_{e}_{q}{tail}.png")
    print(e, "done", flush=True); return kept


if __name__ == "__main__":
    answer, camera, steps, pattern, out, eyes, scans = sys.argv[1:8]; draws = sys.argv[8] if len(sys.argv) > 8 else "-"; share = float(sys.argv[9]) if len(sys.argv) > 9 else 1.0; regional = float(sys.argv[10]) if len(sys.argv) > 10 else None; os.makedirs(out, exist_ok=True); L = lambda f: json.load(open(f)); got = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for k in pool.imap(one, [(int(e), L(answer), L(camera), L(steps), pattern, out, int(scans), draws, share, regional) for e in eyes.split(",")]): got.update(k)
    json.dump(got, open(out + "/numbers.json", "w"), indent=1)
