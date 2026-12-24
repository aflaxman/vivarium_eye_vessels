"""Does the camera make the dark strip beside the larger vessels? One thing of the local background changed at a time, on finished nets.  python strip_cam.py EYE,EYE SEED,SEED"""
import json, pickle, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
import numpy as np
import chain
from make_tiles import grey
from numbers12 import R, numbers12, targets_12
from PIL import Image
from strip import strip
from trunks import trunks
s = json.load(open(HERE / "w10" / "settings.json")); chain.VIA = 333
reference = grey(str(R / "controls_19" / "terheyden.png")); m, d, groups = targets_12()
B = "cam.display.local_background"
V = {"as it is": {}, "share .78 over 13": {B: [0.78, 13.0]}, "share .78 over 17": {B: [0.78, 17.0]}, "share .70 over 17": {B: [0.70, 17.0]}, "share .60 over 22": {B: [0.60, 22.0]}, "wide .10 over 40": {"cam.wide_share": 0.10, "cam.wide_um": 40.0},
     "wide .15 over 40": {"cam.wide_share": 0.15, "cam.wide_um": 40.0}, "wide .20 over 30": {"cam.wide_share": 0.20, "cam.wide_um": 30.0}, "cap .9": {"cam.cap": 0.9}, "cap 1.2": {"cam.cap": 1.2}, "cap 1.2, .6 over 14": {"cam.cap": 1.2, B: [0.6, 14.0]}}
nets = {e: pickle.loads(Path(f"/dev/shm/look/w9/e{e}_net.pkl").read_bytes()) for e in sys.argv[1].split(",")}
show = ["sc two", "alike", "beside wide", "in wide", "cells", "strand", "holes", "rim holes", "power", "spectrum"]
print(f"{'':22s}beside at 10, 15, 20, 25, 30 um (prints .50 .48 .60 .74 .85), spread (1.42 1.05) | walls (1.29 1.72 1.60) | mean | " + " ".join(f"{g[:7]:>7s}" for g in show))
for n, c in V.items():
    rows = []
    for e, made in nets.items():
        for q in sys.argv[2].split(","):
            pic = chain.as_print(chain.scanned(made, {**s, **c}, int(q))); p = "/dev/shm/look/strip_cam.png"; Image.fromarray(pic).save(p)
            v = strip(p); w = trunks(p)[1]; z = numbers12(pic, reference); z = {k: float(np.sqrt(np.mean(np.clip((np.array(z[k]) - m[k]) / d[k], -8, 8) ** 2))) for k in groups}
            rows.append([*v[0][1:6], *v[2], *w, np.mean(list(z.values())), *[z[k] for k in show]])
    a = np.nanmean(rows, 0)
    print(f"{n:22s}" + " ".join(f"{x:.2f}" for x in a[:5]) + ", " + " ".join(f"{x:.2f}" for x in a[5:7]) + " | " + " ".join(f"{x:.2f}" for x in a[7:10]) + f" | {a[10]:.2f} | " + " ".join(f"{x:7.2f}" for x in a[11:]), flush=True)
