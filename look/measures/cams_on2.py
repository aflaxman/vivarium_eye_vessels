"""Kept networks under the camera of a settings file: python cams_on2.py CAMERA.json OUT_PREFIX SEED NAME=NET.pkl ..."""
import json, pickle, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from PIL import Image
s, out, seed = json.load(open(sys.argv[1])), sys.argv[2], int(sys.argv[3])
for g in sys.argv[4:]:
    n, path = g.split("=", 1)
    made = pickle.load(open(path, "rb"))
    raw = chain.scanned(made, s, seed)
    Image.fromarray(raw).save(f"{out}{n}_device.png")
    Image.fromarray(chain.as_print(raw)).save(f"{out}{n}.png")
