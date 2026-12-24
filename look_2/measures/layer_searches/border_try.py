"""The border between the two slabs moved up: python border_try.py OUT.json FOLDER EYE,EYE  (nets of the settings as pushed, /dev/shm/look2/nets_f/as_pushed_*.pkl). Superficial pictures with the bottom of the slab so many um above that of the rule, with the fade of the preset and without."""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
from check14 import *
from rim_cells import cells
if __name__ == "__main__":
    out, folder = Path(sys.argv[1]), Path(sys.argv[2]); folder.mkdir(exist_ok=True); got = json.loads(out.read_text()) if out.exists() else {}
    for e in sys.argv[3].split(","):
        made = pickle.load(open(NETS / f"as_pushed_{e}.pkl", "rb"))
        for up in (0.0, 16.0, 32.0, 48.0):
            for fade in (True, False):
                name = f"up{int(up)}{'' if fade else 'n'}"
                if f"{name}_{e}" in got:
                    continue
                q = presets.preset("plex_3mm_matched", motion=dataclasses.replace(presets.PRESETS["plex_3mm_matched"].motion, event_rate=0.0)); slabs = dict(q.slabs); slabs["superficial"] = dataclasses.replace(slabs["superficial"], bottom=("ZEISS_IPL", -up), **({} if fade else {"fade": (0.0, 0.0, 1.0)})); q = dataclasses.replace(q, slabs=slabs)
                pic = as_print(pictured(made, q, 7000 + int(e))); Image.fromarray(pic).save(folder / f"{name}_{e}.png"); got[f"{name}_{e}"] = {"name": name, "eye": e, "numbers": numbers14(pic, "b"), "cells": [float(v) for v in cells(pic)]}; out.write_text(json.dumps(got)); v = got[f"{name}_{e}"]["cells"]; print(f"{name:6s} {e:5s}" + " | ".join(f"{v[5 * i]:5.1f} {v[5 * i + 1]:6.0f} {v[5 * i + 2]:4.2f} {v[5 * i + 3]:+5.2f} {v[5 * i + 4]:.2f}" for i in range(3)), flush=True)
