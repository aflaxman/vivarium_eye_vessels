"""parts.py TREE IN OUT EYES NAME=BEDS ... : the deep and the superficial picture of a network from some of its beds alone. BEDS: numbers of beds joined by +, t for the drawn trees and side trees (bed -1 or none), e.g. deep=3, deep_mid=3+2."""
import os, pickle, sys, warnings
TREE, IN, OUT, EYES = sys.argv[1], sys.argv[2], sys.argv[3], [int(e) for e in sys.argv[4].split(",")]
sys.path[:0] = [TREE + "/src", os.path.dirname(os.path.abspath(__file__))]; warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image
from print3 import as_print3
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
for e in EYES:
    nd, sg, meta, grid = pickle.load(open(f"{IN}/pk_{e}.pkl", "rb"))
    if e == EYES[0]: print(sg.groupby(["bed", "kind"]).size().to_dict())
    for a in sys.argv[5:]:
        name, beds = a.split("="); keep = {int(b) for b in beds.split("+")}
        some = sg[sg.bed.isin(keep)].reset_index(drop=True)
        s = scene.build_scene(nd, some, meta, surfaces.from_layer_grid(grid), presets.PRESETS["plex_3mm_matched"], tuple(float(v) for v in meta["field"]["centre"]))
        im = acquire.acquire(s, 7000 + e, Acquisition(), slabs=("superficial", "deep")).images
        os.makedirs(f"{OUT}/{name}", exist_ok=True)
        Image.fromarray(as_print3(im["deep"], e * 2)).save(f"{OUT}/{name}/pk_{e}_deep.png"); print(e, name, len(some), flush=True)
