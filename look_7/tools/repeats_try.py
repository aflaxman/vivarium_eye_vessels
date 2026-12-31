"""repeats_try.py CAMERA.json VERSIONS.json NET_PATTERN EYES OUT : pairs of scans of an eye under several cameras ({name: {place: value, "acquire.NAME": value}} over CAMERA.json; no spread of the camera, motion as octa_dataset draws it) and what of them repeats and changes
(repeats_noise.one) -> OUT/NAME/pk_EYE_{0,1}{,_deep}.png and OUT/NAME.npz. env: TREE, JOBS. Then compared by repeats_table.py."""
import json, os, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import dataclasses, pickle
from multiprocessing import Pool
import numpy as np
from PIL import Image
import pack_render as P
from respond import scene_key
from vivarium_eye_vessels.octa import randomise

PLAIN = {k: getattr(P.acquire, k) for k in ("_SLOW_CORR", "_FLUX", "_FLUX_BELOW", "_FLUX_PX", "_GAPS_BELOW", "_SMOOTH_BELOW")}


def one(job):
    e, base, versions, pattern, out = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); scenes = {}
    for name, changes in sorted(versions.items(), key=lambda v: scene_key({**base, **{k: w for k, w in v[1].items() if not k.startswith("acquire.")}})):
        n = json.loads(json.dumps(base))
        for k, v in PLAIN.items(): setattr(P.acquire, k, v)
        for k, v in changes.items():
            if k.startswith("acquire."): setattr(P.acquire, k[8:], v)
            else: n[k] = v
        p = P.changed(P.presets.PRESETS["plex_3mm_export"], n); key = scene_key(n)
        if key not in scenes: scenes = {key: P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))}
        os.makedirs(f"{out}/{name}", exist_ok=True)
        for q in (0, 1):
            seed = e + 100000 * q; shot = P.acquire.acquire(dataclasses.replace(scenes[key], preset=p), seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep"))
            for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(shot.images[slab]).save(f"{out}/{name}/pk_{e}_{q}{tail}.png")
    print(e, "drawn", flush=True)


if __name__ == "__main__":
    camera, versions, pattern, eyes, out = sys.argv[1:6]; V = json.load(open(versions)); os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: pool.map(one, [(int(e), json.load(open(camera)), V, pattern, out) for e in eyes.split(",")], chunksize=1)
