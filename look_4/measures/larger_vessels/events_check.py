"""Whether the pictures of a folder were made with the preset's events or without: python events_check.py NET.pkl EYE PICTURE_PREFIX"""
import os, sys, pickle, dataclasses
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, os.environ["LOOK2_SRC"]]
import numpy as np
from PIL import Image
from whole_camera import pictures
from vivarium_eye_vessels.octa import presets
from vivarium_eye_vessels.octa.randomise import Acquisition
print(Acquisition())
cam = presets.PRESETS["plex_3mm_matched"]; net = pickle.load(open(sys.argv[1], "rb")); e = int(sys.argv[2])
for rate in (cam.motion.event_rate, 0.0):
    c = presets.preset("plex_3mm_matched", motion=dataclasses.replace(cam.motion, event_rate=rate)); p = pictures(net, c, 7000 + e)
    for slab, tail in (("superficial", ""), ("deep", "_deep")):
        old = np.asarray(Image.open(sys.argv[3] + tail + ".export.png").convert("L"), float); d = np.abs(old - p[slab]); print("events", rate, slab, "greatest", d.max(), "mean", d.mean().round(4))
