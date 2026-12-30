"""black_shares.py IN EYE,EYE,EYE : how much of what the labels call visible is black in the picture, and how much of the whole picture (docs/model.md, 13.7).
Two nominal scans (the seeds 1 and 2) of each field IN/net_EYE.pkl under plex_3mm_matched, plex_3mm_export and plex_3mm; black is the grey 0 (a nominal scan)."""
import os, pickle, sys, time, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
from vivarium_eye_vessels.octa import acquire, labels, presets, randomise, scene, surfaces
folder, eyes = Path(sys.argv[1]), [int(e) for e in sys.argv[2].split(",")]; found = {}
for eye in eyes:
    nd, sg, meta, grid = pickle.loads((folder / f"net_{eye}.pkl").read_bytes()); layers = surfaces.from_layer_grid(grid); centre = tuple(float(v) for v in meta["field"]["centre"])
    for name in ("plex_3mm_matched", "plex_3mm_export", "plex_3mm"):
        p = presets.PRESETS[name]; s = scene.build_scene(nd, sg, meta, layers, p, centre); slabs = tuple(p.slabs)
        for seed in (1, 2):
            shot = acquire.acquire(s, seed, randomise.Acquisition(), slabs=slabs); drawn = labels.labels(s, shot, slabs)
            for slab in slabs:
                im = shot.images[slab]; v = drawn[f"visible_{slab}"]; found.setdefault((name, "visible_" + slab), []).append((im[v] == 0).mean()); found.setdefault((name, "whole " + slab), []).append((im == 0).mean())
                found.setdefault((name, "part that is visible " + slab), []).append(v.mean())
            q = drawn["policy_all"]; im = shot.images["superficial"]; found.setdefault((name, "policy_all"), []).append((im[q.astype(bool)] == 0).mean())
        print(time.strftime("%H:%M:%S"), eye, name, flush=True)
for key, v in found.items(): print(f"{key[0]:18s} {key[1]:34s} {min(v):.3f} to {max(v):.3f}, median {np.median(v):.3f} ({len(v)} scans)")
