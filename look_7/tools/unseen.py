"""unseen.py IN_PATTERN OUT EYES [NUMBERS.json]: one saved scan of every network that is there (IN_PATTERN with * for the eye), as octa_dataset draws the scan of the seed of the eye under plex_3mm_export (its strength, gain, black, grain, ground and motion; no blink, shadow, defocus or tilt), at the pixels of the device's own files: OUT/pk_EYE.png and pk_EYE_deep.png. NUMBERS.json has numbers of the preset set anew (places as in fit_cam.py). TREE names the tree, JOBS the processes. Nobody looks at these pictures before the readers do."""
import json, os, pickle, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/mend"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag"]
from multiprocessing import Pool
import numpy as np
from PIL import Image
from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces
assert presets.__file__.startswith(TREE), presets.__file__
ONLY = ("signal", "display_gain", "black_shift", "speckle", "background", "motion")


def preset(numbers):
    if not numbers: return presets.PRESETS["plex_3mm_export"]
    import pack_render as P
    numbers = dict(numbers)
    for short, field in (("bw", "display.background_wide"), ("lb", "display.local_background"), ("near", "noise_beside_flow")):
        if short + ".a" in numbers: numbers[field] = (numbers.pop(short + ".a"), numbers.pop(short + ".um"))
    return P.changed(presets.PRESETS["plex_3mm_export"], numbers)


def one(job):
    e, pattern, out, numbers = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); p = preset(numbers)
    s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); settings = randomise.draw(p, e, only=ONLY)
    shot = acquire.acquire(s, e, settings, slabs=("superficial", "deep")); os.makedirs(out, exist_ok=True)
    for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(shot.images[slab]).save(f"{out}/pk_{e}{tail}.png")
    print(e, settings, flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]; numbers = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
    with Pool(int(os.environ.get("JOBS", 2))) as pool: pool.map(one, [(int(e), pattern, out, numbers) for e in eyes.split(",")], chunksize=1)
