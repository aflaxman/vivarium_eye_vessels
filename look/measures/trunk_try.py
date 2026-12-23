"""Changes of the larger vessels and the twigs (the trees are grown anew for each) seen by calibre.py, trunks.py, mid.py and numbers12.
python trunk_try.py SETTINGS.json CHANGES.json EYE,EYE OUT_FOLDER"""
import json, os, pickle, sys, time, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
import numpy as np
import chain
from PIL import Image
from calibre import calibre
from make_tiles import grey
from mid import mid as middle_
from numbers12 import numbers12, targets_12
from trunks import trunks
reference = grey(str(HERE.parent.parent / "controls_19" / "terheyden.png"))
s, changes, eyes, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3].split(","), Path(sys.argv[4]); out.mkdir(exist_ok=True)
m, d, groups = targets_12()
print("prints (four):               taper p50 9.2 (5.3 to 14.3) | mm by width 25-35 13.6, 35-45 4.7, 45-55 2.0, 55+ 0.6 | width changes 1.29 1.72 1.60 | middle 2.71 (2.55 to 2.86), ends 8.1 (6.5 to 10.3)")
for name, change in changes.items():
    t = {**s, **change}; chain.VIA = int(round(t.get("via", 512))); began = time.time(); rows = []
    for e in eyes:
        net = Path("/dev/shm/look") / f"{out.name}_{name}_{e}.pkl"
        made = pickle.loads(net.read_bytes()) if net.exists() else chain.built(e, t)
        if not net.exists(): net.write_bytes(pickle.dumps(made, protocol=5))
        raw = chain.scanned(made, t, 77); pic = chain.as_print(raw)
        Image.fromarray(raw).save(out / f"{name}_{e}_device.png"); path = str(out / f"{name}_{e}_print.png"); Image.fromarray(pic).save(path)
        h, sl, _, _ = calibre(path); _, w, _ = trunks(path); mm = middle_(path)[0]
        n = numbers12(pic, reference); dev = np.mean([np.sqrt(np.mean(np.clip((np.array(n[g]) - m[g]) / d[g], -8, 8) ** 2)) for g in groups])
        rows.append([np.median(np.abs(sl[:, 0])), h[0], h[1], h[2], h[3] + h[4], *w, mm[0], mm[1], dev])
    a = np.array(rows, float).mean(0)
    print(f"{name:26s} taper {a[0]:5.1f} | mm {a[1]:5.1f} {a[2]:4.1f} {a[3]:4.1f} {a[4]:4.1f} | width changes {a[5]:.2f} {a[6]:.2f} {a[7]:.2f} | middle {a[8]:.2f}, ends {a[9]:.1f} | numbers12 {a[10]:.2f} | {time.time() - began:.0f} s", flush=True)
