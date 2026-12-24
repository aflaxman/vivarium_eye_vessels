"""Which bed makes the net about the dark middle of the superficial picture: python which_bed.py FOLDER EYE,EYE"""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
from check14 import *
from rim_cells import cells
folder = Path(sys.argv[1]); folder.mkdir(exist_ok=True)
for e in sys.argv[2].split(","):
    nd, sg, meta, grid = pickle.load(open(NETS / f"as_pushed_{e}.pkl", "rb")); bed, role = sg["bed"].to_numpy(), sg["role"].to_numpy(); q = presets.preset("plex_3mm_matched", motion=dataclasses.replace(presets.PRESETS["plex_3mm_matched"].motion, event_rate=0.0))
    for name, k in (("all", bed >= 0), ("no3", bed != 3), ("no23", ~np.isin(bed, (2, 3, 4))), ("nolines", ~((bed == 1) & (role == 7))), ("onlytrees", ~np.isin(bed, (2, 3, 4)) & ~((bed == 1) & (role == 7)))):
        pic = as_print(pictured((nd, sg[k].reset_index(drop=True), meta, grid), q, 7000 + int(e))); Image.fromarray(pic).save(folder / f"{name}_{e}.png"); v = cells(pic); print(f"{name:9s} {e:5s}" + " | ".join(f"{v[5 * i]:5.1f} {v[5 * i + 1]:6.0f} {v[5 * i + 2]:4.2f} {v[5 * i + 3]:+5.2f} {v[5 * i + 4]:.2f}" for i in range(3)), flush=True)
