"""Variants of the net and the camera on one eye whose trees are grown once: python var_try.py SETTINGS CHANGES.json EYE OUT_FOLDER"""
import json, sys
from pathlib import Path
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from PIL import Image
chain.REUSE = True
s, changes, eye, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3], Path(sys.argv[4]); out.mkdir(exist_ok=True)
for name, change in changes.items():
    t = {**s, **change}; chain.VIA = int(t.get("via", 512))
    Image.fromarray(chain.as_print(chain.scanned(chain.built(eye, t), t, 77))).save(out / f"{name}_{eye}.png"); print(eye, name, flush=True)
