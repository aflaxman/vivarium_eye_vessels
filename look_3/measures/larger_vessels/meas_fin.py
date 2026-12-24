"""python meas_fin.py FOLDER WORKER WORKERS: the numbers of whole fields: FOLDER/NAME_EYE.json for the upper picture, FOLDER_deep/NAME_EYE.json for the deep one"""
import json, os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_t"); sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from PIL import Image
from search15 import about_the_middle, numbers14
from deep_search import numbers
f, worker, workers = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); d = Path(str(f) + "_deep"); d.mkdir(exist_ok=True)
for i, p in enumerate(sorted(q for q in f.glob("*.png") if "_deep" not in q.name and ".export" not in q.name)):
    if i % workers != worker: continue
    pic = np.asarray(Image.open(p).convert("L"))
    if not p.with_suffix(".json").exists(): p.with_suffix(".json").write_text(json.dumps({"eye": p.stem.split("_")[-1], "x": {}, "numbers": {**numbers14(pic, f"mf{worker}"), "cells about": about_the_middle(pic)}}))
    q = f / (p.stem + "_deep.png")
    if q.exists() and not (d / (p.stem + ".json")).exists(): (d / (p.stem + ".json")).write_text(json.dumps({"eye": p.stem.split("_")[-1], "numbers": {g: np.asarray(v, float).tolist() for g, v in numbers(np.asarray(Image.open(q).convert("L")), q).items()}}))
