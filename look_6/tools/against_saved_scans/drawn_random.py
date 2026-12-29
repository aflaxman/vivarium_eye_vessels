"""drawn_random.py PRESET IN_PATTERN OUT EYES SCANS NAME=NUMBERS.json[,RANDOM.json] ... : scans as octa_dataset draws them (strength, gain, black, grain, ground and motion; no blink, shadow, defocus or tilt) of networks that are there, SCANS of each eye, with numbers of the preset (NUMBERS.json; empty: as it stands) and of the randomiser (RANDOM.json) set anew -> OUT/NAME/pk_EYE_SCAN.png, pk_EYE_SCAN_deep.png. The scan of number q of an eye has the seed EYE + 100000 q (q = 0: the seed of the eye). env: TREE, JOBS."""
import json, os, pickle, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/mend"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag"]
from multiprocessing import Pool
from PIL import Image
import dataclasses
import pack_render as P
from vivarium_eye_vessels.octa import randomise
assert P.presets.__file__.startswith(TREE)
ONLY = ("signal", "display_gain", "black_shift", "speckle", "background", "motion")


def one(job):
    e, versions, pattern, out, preset, scans = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); scenes = {}
    for name, numbers, random in versions:
        p = P.changed(P.presets.PRESETS[preset], dict(numbers)); key = json.dumps({k: v for k, v in sorted(numbers.items()) if k in ("beam_fwhm_um", "overlap_b", "uneven") or (k.startswith(("slabs.", "noise.")) and k.endswith((".top", ".bottom")))})
        if key not in scenes: scenes = {key: P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))}
        s = dataclasses.replace(scenes[key], preset=p); os.makedirs(f"{out}/{name}", exist_ok=True)
        for q in range(scans):
            seed = e + 100000 * q; acq = randomise.draw(p, seed, only=ONLY, params=random or None); here = s
            if os.environ.get("WHITE") and not hasattr(p.display, "gain_rule"):  # the gain of the scan moves the white of its display alone
                b, w, g = p.display.black, p.display.white, acq.display_gain; here = dataclasses.replace(s, preset=P.changed(p, {"display.white": b + (w - b) / g})); acq = dataclasses.replace(acq, display_gain=1.0)
            shot = P.acquire.acquire(here, seed, acq, slabs=("superficial", "deep"))
            for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(shot.images[slab]).save(f"{out}/{name}/pk_{e}_{q}{tail}.png")
    print(e, "done", flush=True)


if __name__ == "__main__":
    preset, pattern, out, eyes, scans = sys.argv[1:6]; versions = []
    for a in sys.argv[6:]:
        name, _, files = a.partition("="); numbers, _, random = files.partition(","); versions.append((name, json.load(open(numbers)) if numbers else {}, json.load(open(random)) if random else {}))
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), versions, pattern, out, preset, int(scans)) for e in eyes.split(",")], chunksize=1)
