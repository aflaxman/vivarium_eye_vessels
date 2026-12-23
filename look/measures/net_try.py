"""One network with changed settings, kept, and its picture.
    python net_try.py SETTINGS.json CHANGES.json NAME EYE OUT_FOLDER [keep]"""
import json, pickle, sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from pathlib import Path
from PIL import Image
s, changes, name, eye, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4], Path(sys.argv[5])
s = {**s, **changes[name]}
t = time.time()
made = chain.built(eye, s)
if "keep" in sys.argv:
    (out / f"{name}_{eye}.pkl").write_bytes(pickle.dumps(made, protocol=5))
raw = chain.scanned(made, s, 77)
Image.fromarray(chain.as_print(raw)).save(out / f"{name}_{eye}.png")
print(eye, name, f"{time.time() - t:.0f} s", flush=True)
