"""breaks_now.py IN EYE[,EYE] : how many breaks along the rows the line detector finds in the superficial pictures of the fields IN/net_EYE.pkl under
plex_3mm_matched, 12 nominal scans (the seeds 1 to 12) of each: as the preset is, with its events and no drift, with its drift and no events, and at rest;
and under plex_3mm_export, 8 nominal scans (the seeds 1 to 8): as it is, with a drift of 1.0 um and without one (docs/model.md, 13.10)."""
import dataclasses, pickle, sys, time, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
from vivarium_eye_vessels.octa import acquire, motion, presets, randomise, scene, surfaces
from vivarium_eye_vessels.vnv import octa_measures as om
folder, eyes = Path(sys.argv[1]), [int(e) for e in sys.argv[2].split(",")]
def other(p, **new): return dataclasses.replace(p, motion=dataclasses.replace(p.motion, **new))
M, X = presets.PRESETS["plex_3mm_matched"], presets.PRESETS["plex_3mm_export"]
RUNS = [("matched, as it is", M, 12, 1.0), ("matched, no drift", other(M, drift_um=0.0), 12, 1.0), ("matched, no events", other(M, event_rate=0.0), 12, 1.0), ("matched, at rest", M, 12, 0.0),
        ("export, as it is", X, 8, 1.0), ("export, a drift of 1.0 um", other(X, drift_um=1.0), 8, 1.0), ("export, no drift", other(X, drift_um=0.0), 8, 1.0)]
import os
RUNS = [r for r in RUNS if r[0].startswith(os.environ.get("ONLY", ""))]
print("drift of the two", M.motion.drift_um, X.motion.drift_um, "events", M.motion.event_rate, X.motion.event_rate)
total = {}
for eye in eyes:
    nd, sg, meta, grid = pickle.loads((folder / f"net_{eye}.pkl").read_bytes())
    centre = tuple(float(v) for v in meta["field"]["centre"]); layers = surfaces.from_layer_grid(grid); scenes = {}
    for name, p, count, amount in RUNS:
        s = scene.build_scene(nd, sg, meta, layers, p, centre)
        for seed in range(1, count + 1):
            shot = acquire.acquire(s, seed, dataclasses.replace(randomise.Acquisition(), motion=amount), slabs=("superficial",))
            picture = np.asarray(shot.images["superficial"], dtype=float); um = 3000.0 / picture.shape[0]; valid = om.valid_mask(None, picture.shape)
            wide = om.wide_vessels(picture, um, valid)
            found = om.line_events(picture, valid, wide["V"], axis=0)
            total.setdefault(name, []).append((eye, len(motion.plan(p, seed, 0, amount, 0).events), found["breaks"]))
        print(time.strftime("%H:%M:%S"), eye, name, sum(t[1] for t in total[name] if t[0] == eye), "events", sum(t[2] for t in total[name] if t[0] == eye), "breaks", flush=True)
for name, rows in total.items():
    print(f"{name:28s} {len(rows)} scans, {sum(r[1] for r in rows)} events, {sum(r[2] for r in rows)} breaks, {sum(r[2] for r in rows) / len(rows):.2f} a picture")
