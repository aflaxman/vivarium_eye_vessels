"""mean_many.py CAMERA.json NET_PATTERN EYES N OUT [CHANGES.json] : the mean of N scans of an eye that does not move: what a layout shows when next to no noise is left -> OUT/pk_EYE_0_deep.png. CHANGES: places of the camera set anew."""
import dataclasses, json, os, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import pickle
from multiprocessing import Pool
import numpy as np
from PIL import Image
import pack_render as P
from vivarium_eye_vessels.octa import randomise


def one(job):
    e, n, pattern, many, out = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); p = P.changed(P.presets.PRESETS["plex_3mm_export"], n); s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
    still = dataclasses.replace(randomise.draw(p, e, only=()), motion=0.0)  # (up to 30 Dec 19:20Z the eye moved here: two scans stood 14 to 22 um apart and their mean was smeared)
    got = [np.asarray(P.acquire.acquire(s, e + 100000 * q, still, slabs=("deep",)).images["deep"], float) for q in range(many)]
    os.makedirs(out, exist_ok=True); Image.fromarray(np.clip(np.rint(np.mean(got, 0)), 0, 255).astype(np.uint8)).save(f"{out}/pk_{e}_0_deep.png"); print(e, flush=True)


if __name__ == "__main__":
    camera, pattern, eyes, many, out = sys.argv[1:6]; n = json.load(open(camera))
    if len(sys.argv) > 6: n.update(json.load(open(sys.argv[6])))
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), n, pattern, int(many), out) for e in eyes.split(",")], chunksize=1)
