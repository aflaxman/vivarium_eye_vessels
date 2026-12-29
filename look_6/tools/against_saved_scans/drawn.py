"""drawn.py PRESET IN_PATTERN OUT EYES NAME=NUMBERS.json ... : nominal scans of networks that are there (IN_PATTERN with * for the eye) with numbers of the preset set anew, by the rules of the package alone (no trial rule) -> OUT/NAME/pk_EYE.png, pk_EYE_deep.png. A name without numbers ("NAME=") is the preset as it stands. env: TREE, JOBS, SCAN."""
import json, os, pickle, sys
S = "SCRATCH"; sys.path[:0] = [os.environ.get("TREE", S + "/mend") + "/src", S + "/tools", S + "/next/diag"]
from multiprocessing import Pool
from PIL import Image
import pack_render as P


def one(job):
    e, versions, pattern, out, preset = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb"))
    for name, numbers in versions:
        p = P.changed(P.presets.PRESETS[preset], dict(numbers)); s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
        im = P.acquire.acquire(s, 7000 + e + 100000 * int(os.environ.get("SCAN", "0")), P.Acquisition(), slabs=("superficial", "deep")).images; os.makedirs(f"{out}/{name}", exist_ok=True)
        for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(im[slab]).save(f"{out}/{name}/pk_{e}{tail}.png")
    print(e, "done", flush=True)


if __name__ == "__main__":
    preset, pattern, out, eyes = sys.argv[1:5]; versions = [(n, json.load(open(f)) if f else {}) for n, _, f in (a.partition("=") for a in sys.argv[5:])]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), versions, pattern, out, preset) for e in eyes.split(",")], chunksize=1)
