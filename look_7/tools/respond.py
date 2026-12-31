"""respond.py CAMERA.json STEPS.json IN_PATTERN EYES OUT.npz : how the statistics of a deep picture (texture.py and evenness.py) answer to numbers of the camera. CAMERA.json: places as drawn_random.py takes them; STEPS.json: {name: [step, places...]}: a
place is moved by +step and by -step ("x" in the first entry: by the factors 1 + step and 1 - step). One scan of each eye, the same seed for all. OUT: names of statistics, base (eyes, stats), plus and minus (numbers, eyes, stats)."""
import json, os, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import dataclasses, pickle, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image
import pack_render as P
from vivarium_eye_vessels.octa import randomise


def at(numbers, place):
    """The number at a place as "slabs.deep.gain", "removal_wide.0" or "uneven.capillaries.0"."""
    for k in numbers:
        if place == k: return numbers, k
        if place.startswith(k + "."):
            here = numbers[k]; rest = place[len(k) + 1:].split(".")
            for r in rest[:-1]: here = here[int(r)] if isinstance(here, list) else here[r]
            return here, (int(rest[-1]) if isinstance(here, list) else rest[-1])
    raise KeyError(place)


def moved(numbers, places, by, factor):
    n = json.loads(json.dumps(numbers))
    for p in places: h, k = at(n, p); h[k] = h[k] * (1 + by) if factor else h[k] + by
    return n


def scene_key(numbers): return json.dumps({k: v for k, v in sorted(numbers.items()) if k in ("beam_fwhm_um", "overlap_b", "uneven")})


def one(job):
    pattern, e, versions, folder = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); scenes = {}
    for name, numbers in sorted(versions, key=lambda v: scene_key(v[1])):
        p = P.changed(P.presets.PRESETS["plex_3mm_export"], numbers); key = scene_key(numbers)
        if key not in scenes: scenes = {key: P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))}
        acq = randomise.draw(p, e, only=("motion",)); shot = P.acquire.acquire(dataclasses.replace(scenes[key], preset=p), e, acq, slabs=("superficial", "deep")); Image.fromarray(shot.images["deep"]).save(f"{folder}/{name}_{e}.png")
    return e


if __name__ == "__main__":
    camera, steps, pattern, eyes, out = sys.argv[1:6]; base = json.load(open(camera)); steps = json.load(open(steps)); folder = out + ".d"; os.makedirs(folder, exist_ok=True); versions = [("base", base)]
    for n, (step, factor, *places) in steps.items(): versions += [(f"{n}+", moved(base, places, step, factor)), (f"{n}-", moved(base, places, -step, factor))]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: pool.map(one, [(pattern, int(e), versions, folder) for e in eyes.split(",")], chunksize=1)
    print("drawn", flush=True); subprocess.run(["/opt/vml/bin/python", "-B", S + "/tools_real/respond_stats.py", folder, eyes, out, ",".join(steps)], check=True)
