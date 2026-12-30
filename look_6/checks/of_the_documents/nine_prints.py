"""nine_prints.py IN_PATTERN OUT EYES : a nominal scan of every network under plex_3mm_matched, both slabs, as a printed figure shows it (tools/print3.py)
-> OUT/pk_EYE.png, pk_EYE_deep.png, and .export.png as the camera gives them. PYTHONPATH names the tree."""
import os, pickle, sys
sys.path.insert(0, "SCRATCH/tools")
from PIL import Image
from print3 import as_print3
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition

pattern, out, eyes = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
for e in (int(v) for v in eyes.split(",")):
    nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb"))
    s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), presets.PRESETS["plex_3mm_matched"], tuple(float(v) for v in meta["field"]["centre"]))
    im = acquire.acquire(s, 7000 + e, Acquisition(), slabs=("superficial", "deep")).images
    for slab, tail in (("superficial", ""), ("deep", "_deep")):
        Image.fromarray(im[slab]).save(f"{out}/pk_{e}{tail}.export.png"); Image.fromarray(as_print3(im[slab], e * 2)).save(f"{out}/pk_{e}{tail}.png")
    print(e, "done", flush=True)
