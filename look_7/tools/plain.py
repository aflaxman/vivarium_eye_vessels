"""plain.py TREE PRESET IN_PATTERN OUT EYES : nominal scans of networks that are there (IN_PATTERN with * for the eye) with a preset as the package under TREE/src has it, by that package alone -> OUT/pk_EYE.png, pk_EYE_deep.png. env: JOBS, SCAN."""
import os, pickle, sys
sys.path.insert(0, sys.argv[1] + "/src")
from multiprocessing import Pool
from PIL import Image
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition


def one(job):
    e, pattern, out, preset = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb"))
    s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), presets.PRESETS[preset], tuple(float(v) for v in meta["field"]["centre"]))
    im = acquire.acquire(s, 7000 + e + 100000 * int(os.environ.get("SCAN", "0")), Acquisition(), slabs=("superficial", "deep")).images; os.makedirs(out, exist_ok=True)
    for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(im[slab]).save(f"{out}/pk_{e}{tail}.png")
    print(e, "done", flush=True)


if __name__ == "__main__":
    tree, preset, pattern, out, eyes = sys.argv[1:6]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, preset) for e in eyes.split(",")], chunksize=1)
