"""drawn_own.py CAMERA.json IN_PATTERN OUT EYES SCANS [RANDOMISER.json] : scans of networks that are there with the numbers of CAMERA.json over plex_3mm_export, every setting of a scan drawn by the package's own randomiser (randomise.draw), but no blink; RANDOMISER.json: numbers of randomise.PARAMS in the place of those of the preset.
-> OUT/pk_EYE_SCAN.png, OUT/pk_EYE_SCAN_deep.png, OUT/settings.json. env TREE, JOBS, SEEDS (a number added to every seed)."""
import dataclasses, json, os, pickle, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/mend"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
from multiprocessing import Pool
import numpy as np
from PIL import Image
import pack_render as P
from vivarium_eye_vessels.octa import randomise


def one(job):
    e, numbers, own, pattern, out, scans = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); kept = {}; p = P.changed(P.presets.PRESETS["plex_3mm_export"], numbers); only = [f.name for f in dataclasses.fields(randomise.Acquisition) if f.name != "blinks"]
    s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
    for q in range(scans):
        seed = e + 100000 * q + int(os.environ.get("SEEDS", 0)); a = randomise.draw(p, seed, only=only, params=own or None); shot = P.acquire.acquire(s, seed, a, slabs=("superficial", "deep")); kept[f"{e}_{q}"] = dataclasses.asdict(a)
        for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(shot.images[slab]).save(f"{out}/pk_{e}_{q}{tail}.png")
    print(e, "done", flush=True); return kept


if __name__ == "__main__":
    camera, pattern, out, eyes, scans = sys.argv[1:6]; own = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else {}; os.makedirs(out, exist_ok=True); got = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for k in pool.imap(one, [(int(e), json.load(open(camera)), own, pattern, out, int(scans)) for e in eyes.split(",")]): got.update(k)
    json.dump(got, open(out + "/settings.json", "w"), indent=1)
