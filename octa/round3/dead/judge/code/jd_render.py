"""One scan of a network through the instrument model that is being built for the package (the coordinator's note of
12:49: unfinished code on a side branch, presets not fitted, no residual motion: A LOOK, NOT A MEASUREMENT OF A DEVICE).
The coordinator's render_one.py with one change: the pictures are saved as arrays.

    python jd_render.py PREFIX PRESET OUT.npz [SEED]
"""
import json
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
nodes = pd.read_parquet(prefix + "_nodes.parquet")
segments = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
layer_grid = dict(np.load(prefix + "_layers.npz"))
preset = presets.PRESETS[preset_name]
t0 = time.time()
try:
    scene.check_network(nodes, segments, meta)
    surf = surfaces.from_layer_grid(layer_grid)
except Exception as problem:  # a network of before the format had a version
    print("not read as it is:", str(problem)[:200])
    nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)
made = scene.build_scene(nodes, segments, meta, surf, preset)
t1 = time.time()
shot = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0))
print("scene", round(t1 - t0, 1), "s; shot", round(time.time() - t1, 1), "s; pictures", {k: v.shape for k, v in shot.images.items()}, "notes", getattr(made, "notes", None))
np.savez_compressed(out, **{k: np.asarray(v) for k, v in shot.images.items()}, centre=np.asarray(meta["field"]["centre"], float), preset=np.asarray(preset_name))
