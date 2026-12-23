"""old vessels under the new camera, new vessels under the package's camera of today. python cross_shot.py"""
import json, pickle, sys
HERE = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/"
sys.path.insert(0, HERE)
import chain
from PIL import Image
s = json.load(open(HERE + "w10/settings.json")); chain.VIA = int(s["via"])
for e in ("6001", "12", "2006"):
    raw = chain.scanned(pickle.load(open(f"/dev/shm/look/pack_{e}.pkl", "rb")), s, 77)
    Image.fromarray(raw).save(HERE + f"x3/cross/old_vessels_new_camera_{e}_device.png"); Image.fromarray(chain.as_print(raw)).save(HERE + f"x3/cross/old_vessels_new_camera_{e}_print.png")
plain = {"dim": 1.0, "via": s["via"]}
for e in ("6001", "12", "2006"):
    raw = chain.scanned(pickle.load(open(HERE + f"w9/e{e}_net.pkl", "rb")), plain, 77)
    Image.fromarray(raw).save(HERE + f"x3/cross/new_vessels_old_camera_{e}_device.png"); Image.fromarray(chain.as_print(raw)).save(HERE + f"x3/cross/new_vessels_old_camera_{e}_print.png")
print("done")
