"""by_bed.py IN OUT EYES : superficial pictures (package copy, camera without shares) of networks with only some of their beds, to see which vessels a pattern is made of -> OUT/pk_EYE_{all,1,2}.png"""
import dataclasses, os, pickle, sys
S = "SCRATCH"; sys.path[:0] = [S + "/mend/src", S + "/tools"]
import numpy as np
from PIL import Image
from print3 import as_print3
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
IN, OUT, eyes = sys.argv[1], sys.argv[2], [int(e) for e in sys.argv[3].split(",")]; os.makedirs(OUT, exist_ok=True)
for e in eyes:
    nd, sg, meta, grid = pickle.load(open(f"{IN}/pk_{e}.pkl", "rb")); p = dataclasses.replace(presets.PRESETS["plex_3mm_matched"], uneven=None)
    for name, out in (("all", ()), ("no2", (2,)), ("no1", (1,))):
        s2 = sg.copy()
        if out:
            thin = np.isin(sg["bed"].to_numpy(), out) & (sg["kind"].to_numpy() == 3); s2.loc[thin, "radius"] = 0.0002
        s = scene.build_scene(nd, s2, meta, surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
        im = acquire.acquire(s, 7000 + e, Acquisition(), slabs=("superficial",)).images["superficial"]; Image.fromarray(as_print3(im, e * 2)).save(f"{OUT}/pk_{e}_{name}.png"); print(e, name, flush=True)
