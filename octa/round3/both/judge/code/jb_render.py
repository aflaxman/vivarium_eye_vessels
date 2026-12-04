"""A copy of updates/instrument_try/render_one.py (the coordinator's note of 12:49 in octa/round3/dead) that keeps the arrays:
one nominal scan of a saved network through the instrument code of the worktree wt/octa_6 (read only, unfinished code: a
picture from it is a look and not a measurement of a device).   jb_render.py PREFIX PRESET OUT.npz [SEED]"""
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
    how = "as it is"
except Exception as problem:  # a network of before the format had a version
    how = "legacy_network (" + str(problem)[:120] + ")"
    nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)
made = scene.build_scene(nodes, segments, meta, surf, preset)
t1 = time.time()
shot = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0))
np.savez_compressed(out, **{k: np.asarray(v) for k, v in shot.images.items()})
print("rendered", prefix.split("/")[-2:], preset_name, "read", how, "| scene", round(t1 - t0, 1), "s, shot", round(time.time() - t1, 1), "s | pictures", {k: v.shape for k, v in shot.images.items()},
      "| notes", str(getattr(made, "notes", None))[:300])
