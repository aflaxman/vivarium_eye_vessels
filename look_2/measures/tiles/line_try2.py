"""trunk_try with the trees of an eye grown once (changes of the net and the camera alone)."""
import json, sys, time, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
import numpy as np
import chain
from PIL import Image
from make_tiles import grey
from mid import mid as middle_
from numbers12 import numbers12, targets_12
from calibre import calibre
from strip import strip
from trunks import trunks
chain.REUSE = True
reference = grey(str(HERE.parent.parent / "controls_19" / "terheyden.png"))
s, changes, eyes, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3].split(","), Path(sys.argv[4]); out.mkdir(exist_ok=True)
m, d, groups = targets_12(); show = ["sc two", "alike", "beside wide", "in wide", "cells", "strand", "stream", "holes", "rim holes", "power"]
print("prints: width changes 1.29 1.72 1.60 | axis 0.77 1.59 4.8 | middle 2.71, ends 8.1 | beside .48 .60 .74 .85 .93, spread 1.42 1.05, along 9.2                     " + " ".join(f"{g[:7]:>7s}" for g in show))
for name, change in changes.items():
    t = {**s, **change}; chain.VIA = int(round(t.get("via", 512))); began = time.time(); rows, by = [], []
    for e in eyes:
        raw = chain.scanned(chain.built(e, t), t, 77); pic = chain.as_print(raw)
        Image.fromarray(raw).save(out / f"{name}_{e}_device.png"); path = str(out / f"{name}_{e}_print.png"); Image.fromarray(pic).save(path)
        a, w, _ = trunks(path); mm = middle_(path)[0]; n = numbers12(pic, reference)
        z = {g: np.sqrt(np.mean(np.clip((np.array(n[g]) - m[g]) / d[g], -8, 8) ** 2)) for g in groups}
        st = strip(path); sl = np.array(calibre(path)[1])
        rows.append([*w, *a, mm[0], mm[1], np.mean(list(z.values())), *st[0][2:7], st[2][0], st[2][1], np.median(np.abs(sl[:, 0]))]); by.append([z[g] for g in show])
    a, b = np.nanmean(np.array(rows, float), 0), np.mean(by, 0)
    print(f"{name:14s} width changes {a[0]:.2f} {a[1]:.2f} {a[2]:.2f} | axis {a[3]:.2f} {a[4]:.2f} {a[5]:.2f} | middle {a[6]:.2f}, ends {a[7]:.1f} | mean {a[8]:.2f} | beside at 15 to 35 um {a[9]:.2f} {a[10]:.2f} {a[11]:.2f} {a[12]:.2f} {a[13]:.2f}, spread {a[14]:.2f} {a[15]:.2f}, along {a[16]:.1f} | " + " ".join(f"{v:7.2f}" for v in b) + f" | {time.time() - began:.0f} s", flush=True)
