"""parts_of_lines.py NET.pkl : into how many parts the centre lines of the superficial slab fall in a picture of 1,024 pixels (docs/model.md, 13.7): two nominal scans and one at rest, for both presets for side trees."""
import dataclasses, pickle, sys, warnings
from pathlib import Path
import numpy as np
from scipy import ndimage
warnings.filterwarnings("ignore")
from vivarium_eye_vessels.octa import acquire, labels, presets, randomise, scene, surfaces
nd, sg, meta, grid = pickle.loads(Path(sys.argv[1]).read_bytes()); layers = surfaces.from_layer_grid(grid); centre = tuple(float(v) for v in meta["field"]["centre"])
for name in ("plex_3mm_matched", "plex_3mm_export"):
    q = presets.preset(name, export_pixels=1024)
    s = scene.build_scene(nd, sg, meta, layers, q, centre)
    for seed, motion in ((1, 1.0), (2, 1.0), (1, 0.0)):
        shot = acquire.acquire(s, seed, dataclasses.replace(randomise.Acquisition(), motion=motion), slabs=("superficial",)); drawn = labels.labels(s, shot, ("superficial",), policies=False)
        line = drawn["centreline_superficial"]; lab, n = ndimage.label(line, np.ones((3, 3))); size = np.bincount(lab.ravel())[1:]
        print(name, "seed", seed, "motion", motion, line.shape, "parts", n, "of one pixel", int((size == 1).sum()), flush=True)
