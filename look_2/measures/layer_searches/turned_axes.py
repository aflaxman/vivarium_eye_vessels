"""How much of the lean of the fine threads towards the rows is the net's and how much the camera's: the same networks as they are and turned on their side.  python turned_axes.py"""
import dataclasses, sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2/src_b", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from vivarium_eye_vessels.octa import presets, scene, surfaces, acquire
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import interchange
from numbers14 import as_print, reference
from uneven import at_the_tissue
import inspect, axes as ax
q = presets.preset("plex_3mm_matched"); cam = presets.preset("plex_3mm_matched", motion=dataclasses.replace(q.motion, event_rate=0.0))
from numbers6 import last
got = {"as it is": [], "turned": []}
for e in range(101, 141, 3):
    nd, sg, meta, grid = interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6")
    tn = nd.copy(); tn["x"], tn["y"] = nd["y"].to_numpy().copy(), nd["x"].to_numpy().copy()
    tg = {k: (v.T if getattr(v, "ndim", 0) == 2 else v) for k, v in grid.items()}; tg["x"], tg["y"] = grid["y"], grid["x"]
    for kind, n, g in (("as it is", nd, grid), ("turned", tn, tg)):
        one = scene.build_scene(n, sg, meta, surfaces.from_layer_grid(g), cam, (0.0, 0.0))
        got[kind].append(last(at_the_tissue(as_print(acquire.acquire(one, 1, Acquisition(), slabs=("superficial",)).images["superficial"]), reference))["axes"])
a, t = np.array(got["as it is"]), np.array(got["turned"]); n = len(a)
print("cos2, sin2, share by rows, columns, diagonals"); print("as it is ", np.round(a.mean(0), 3), "se", np.round(a.std(0, ddof=1) / n**.5, 3)); print("turned   ", np.round(t.mean(0), 3), "se", np.round(t.std(0, ddof=1) / n**.5, 3))
print("camera (mean of both)", np.round(0.5 * (a + t).mean(0), 3), " net (half the difference)", np.round(0.5 * (a - t).mean(0), 3), "se", np.round(0.5 * (a - t).std(0, ddof=1) / n**.5, 3))
print("by eye, cos2 of the net", np.round(0.5 * (a - t)[:, 0], 3))
