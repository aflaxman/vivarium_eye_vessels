"""Is the camera the same along the rows and across them? The same network as it is and turned on its side (x and y exchanged), five scans each; what calibre.py counts on the four sides,
and the brightness and width of the vessels of 21 um and wider that run along x and along y.  python turned.py"""
import json, os, sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2/src_b", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np, pandas as pd
from PIL import Image
from vivarium_eye_vessels.octa import presets, scene, surfaces, acquire
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import interchange
from calibre import calibre
from numbers14 import as_print
import dataclasses
q = presets.preset("plex_3mm_matched")
CAMS = {"as it is": presets.preset("plex_3mm_matched", motion=dataclasses.replace(q.motion, event_rate=0.0))}
for name, change in (("no drift", {"motion": dataclasses.replace(q.motion, event_rate=0.0, drift_um=0.0)}), ("overlap 0", {"motion": dataclasses.replace(q.motion, event_rate=0.0), "overlap_b": 0.0})):
    try:
        CAMS[name] = presets.preset("plex_3mm_matched", **change)
    except Exception as err:
        print(name, "refused:", str(err)[:200])
rows = {}
for e in (101, 105, 107, 112, 120, 122):
    nd, sg, meta, grid = interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6")
    tn = nd.copy(); tn["x"], tn["y"] = nd["y"].to_numpy().copy(), nd["x"].to_numpy().copy()
    tg = {k: (v.T if getattr(v, "ndim", 0) == 2 else v) for k, v in grid.items()}; tg["x"], tg["y"] = grid["y"], grid["x"]
    for c, cam in CAMS.items():
        for kind, n, g in (("as it is", nd, grid), ("turned", tn, tg)):
            one = scene.build_scene(n, sg, meta, surfaces.from_layer_grid(g), cam, (0.0, 0.0))
            for s in (1, 2):
                pic = as_print(acquire.acquire(one, s, Acquisition(), slabs=("superficial",)).images["superficial"])
                f = f"/dev/shm/look2/turned.png"; Image.fromarray(pic).save(f); t = calibre(f)[2]
                t = t if kind == "as it is" else [t[3], t[2], t[1], t[0]]  # in the frame of the eye: what was y is x: right side of the turned picture is the top
                rows.setdefault((c, kind), []).append(t)
for k, v in rows.items():
    m = np.mean(v, 0); print(f"{k[0]:10s} {k[1]:9s} up+down (vessels along y) {m[:2].sum():.2f}   sides (vessels along x) {m[2:].sum():.2f}   {np.round(m, 1)}")
