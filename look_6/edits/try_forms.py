import sys, pickle, dataclasses, time; sys.path[:0] = ["SCRATCH/mend/src"]
import numpy as np
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
nd, sg, meta, grid = pickle.load(open("/dev/shm/d/next/L6/pk_203.pkl", "rb")); base = presets.PRESETS["plex_3mm_matched"]
s0 = None
for name, more in (("as it is", {}), ("uneven", {"uneven_flow": (0.3, 0.4)}), ("beam", {"speckle_rule": "beam"}), ("both", {"uneven_flow": (0.3, 0.4), "speckle_rule": "beam"})):
    p = dataclasses.replace(base, **more); t = time.time(); s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); u = time.time(); shot = acquire.acquire(s, 7203, Acquisition(), slabs=("superficial", "deep")); v = time.time()
    w = s.pieces.weight; fine = (s.pieces.kind == 3) & np.isin(s.pieces.bed, (2, 3)); crown = (s.pieces.kind == 2) & (s.pieces.bed == 3); rest = ~fine & ~crown
    print(name, "scene", round(u - t, 1), "scan", round(v - u, 1), "deep mean", shot.images["deep"].mean().round(1), "sup", shot.images["superficial"].mean().round(1), "weights", w[fine].min().round(3), w[fine].mean().round(3), w[crown].min().round(3), w[crown].mean().round(3), w[rest].min(), {k: v for k, v in shot.record["forms"].items() if k in ("uneven_flow", "speckle_rule")})
