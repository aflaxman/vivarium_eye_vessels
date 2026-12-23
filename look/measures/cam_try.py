"""Saved networks under changed cameras.
    python cam_try.py SETTINGS.json CHANGES.json OUT_FOLDER EYE [EYE ...]
CHANGES.json: {name: {setting: value}}; pictures go to OUT_FOLDER/<name>_<eye>.png"""
import json, pickle, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from pathlib import Path
from PIL import Image
s, changes, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), Path(sys.argv[3])
chain.VIA = int(round(s.get("via", 512)))
out.mkdir(exist_ok=True)
for eye in sys.argv[4:]:
    made = pickle.load(open(chain.HERE / "w8" / f"e{eye}_net.pkl", "rb"))
    for name, change in changes.items():
        t = time.time()
        raw = chain.scanned(made, {**s, **change}, 77)
        Image.fromarray(chain.as_print(raw)).save(out / f"{name}_{eye}.png")
        print(eye, name, f"{time.time() - t:.0f} s", flush=True)
