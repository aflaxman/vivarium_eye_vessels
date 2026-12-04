"""First look: render a stand-in with each preset. python -I try_render.py OUT.png"""
import sys
import time
import tracemalloc
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import instrument as oi
import labels as lb
import standin
from look import sheet

nodes, segments, meta = standin.load("eye2001_3mm")
tiles = []
for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
    preset = oi.PRESETS[name]
    t0 = time.time()
    scene = oi.Scene(nodes, segments, meta, preset)
    t1 = time.time()
    shot = oi.render(scene, seed=1)
    t2 = time.time()
    lab = lb.labels(scene, shot)
    t3 = time.time()
    print(f"{name}: scene {t1 - t0:.2f} s, render {t2 - t1:.2f} s, labels {t3 - t2:.2f} s; layers {[(l['slab'], l['group'], l['bed'], round(l['depth'], 3)) for l in scene.layers]}")
    for slab in ("superficial", "deep_raw", "deep", "all"):
        tiles.append((f"{name} {slab}", shot.images[slab].astype(float)))
sheet(tiles, 4, 2, sys.argv[1], "first look at the prototype with the starting presets")
