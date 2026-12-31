"""draw.py PRESET IN_PATTERN OUT EYES NAME=JSON ... : nominal scans of networks that are there (IN_PATTERN with * for the eye), at the pixels of the device's own files, with numbers of the preset set anew (places as in next/diag/pack_render.py) -> OUT/NAME/pk_EYE.png, pk_EYE_deep.png. TREE, JOBS as there; SCAN=n takes other scans (seed 7000 + eye + 100000 n); PRINT=1 saves them as prints as well."""
import json, os, pickle, sys, time
S = "SCRATCH"; sys.path[:0] = [os.environ.get("TREE", S + "/mend") + "/src", S + "/tools", S + "/next/diag"]
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, S + "/tools_real")
import pack_render as P, two_rules, even_speckle, noise_taken
from print3 import as_print3


def one(job):
    e, versions, pattern, out, preset = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb"))
    for name, numbers in versions:
        numbers = dict(numbers); rule = numbers.pop("shares", None); P.scene.uneven.shares = P.by_bed(rule) if rule else P.OF_THE_PACKAGE
        feet = numbers.pop("feet", None); P.scene.uneven.shares = P.by_foot(feet, P.scene.uneven.shares) if feet else P.scene.uneven.shares
        even_speckle.on(P.acquire, *numbers.pop("even", (0.0,)))
        two_rules.on(P.acquire, numbers.pop("row.along", 0.0), tuple(numbers.pop("wide", (0.0, 0.0))))
        taken = numbers.pop("taken", None); noise_taken.on(P, *(taken or ()))
        if taken: numbers["removal_noise"] = (1e-9, 0.0)
        p = P.changed(P.presets.PRESETS[preset], numbers); s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
        im = P.acquire.acquire(s, 7000 + e + 100000 * int(os.environ.get("SCAN", "0")), P.Acquisition(), slabs=("superficial", "deep")).images; os.makedirs(f"{out}/{name}", exist_ok=True)
        for slab, tail in (("superficial", ""), ("deep", "_deep")):
            Image.fromarray(im[slab]).save(f"{out}/{name}/pk_{e}{tail}.png")
            if os.environ.get("PRINT"): Image.fromarray(as_print3(im[slab], e * 2)).save(f"{out}/{name}/print_{e}{tail}.png")
    print(e, "done", flush=True)


if __name__ == "__main__":
    preset, pattern, out, eyes = sys.argv[1:5]; versions = [(a.split("=", 1)[0], json.loads(a.split("=", 1)[1])) for a in sys.argv[5:]]
    with Pool(int(os.environ.get("JOBS", 2))) as pool: pool.map(one, [(int(e), versions, pattern, out, preset) for e in eyes.split(",")], chunksize=1)
