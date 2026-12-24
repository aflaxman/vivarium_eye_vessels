"""Which part of the camera favours threads along the rows: five networks as they are and turned on their side (their own lean cancels in the mean), one part of the camera changed at a time.
cos of twice the angle to the rows, and the shares by rows, columns and diagonals.  python rows_why.py"""
import dataclasses, sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2/src_b", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from vivarium_eye_vessels.octa import presets, scene, surfaces, acquire
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import interchange
from numbers14 import as_print, reference
from uneven import at_the_tissue
from numbers6 import last
q = presets.preset("plex_3mm_matched"); mo = dataclasses.replace(q.motion, event_rate=0.0); n0 = q.noise[0]
V = {"as it is": {}, "no drift": {"motion": dataclasses.replace(mo, drift_um=0.0)}, "overlap 0.65": {"overlap_b": 0.65}, "beam 14": {"beam_fwhm_um": 14.0}, "noise alike": {"noise": (dataclasses.replace(n0, corr_fast_px=0.70, corr_slow_px=0.70), q.noise[1])}, "no speckle": {"speckle_cv": 0.0},
     "no gaps": {"gaps": dataclasses.replace(q.gaps, looks=0.05)}, "duty 0.5": {"scan_duty": 0.5}}
got = {}
for name, change in V.items():
    try:
        cam = presets.preset("plex_3mm_matched", **{"motion": mo, **change})
    except Exception as err:  # noqa: BLE001
        print(name, "refused", str(err)[:150]); continue
    rows = []
    for e in (101, 107, 113, 122, 131):
        nd, sg, meta, grid = interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); tn = nd.copy(); tn["x"], tn["y"] = nd["y"].to_numpy().copy(), nd["x"].to_numpy().copy(); tg = {k: (v.T if getattr(v, "ndim", 0) == 2 else v) for k, v in grid.items()}; tg["x"], tg["y"] = grid["y"], grid["x"]
        for n, g in ((nd, grid), (tn, tg)):
            rows.append(last(at_the_tissue(as_print(acquire.acquire(scene.build_scene(n, sg, meta, surfaces.from_layer_grid(g), cam, (0.0, 0.0)), 1, Acquisition(), slabs=("superficial",)).images["superficial"]), reference))["axes"])
    a = np.mean(rows, 0); print(f"{name:14s} cos2 {a[0]:.3f}   rows {a[2]:.3f} columns {a[3]:.3f} diagonals {a[4]:.3f} {a[5]:.3f}", flush=True)
print("prints         cos2 0.060   rows 0.270 columns 0.217 diagonals 0.256 0.257")
