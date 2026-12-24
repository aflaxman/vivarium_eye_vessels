"""What makes the walls of the larger vessels uneven in the pictures: python walls_why.py EYE,EYE   (nets as pushed, cut at the border of the layers)"""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
from check14 import *
from numbers14 import about, targets_14
import search14 as s14
M, SD, _ = targets_14(); print("prints  walls", np.round(M["walls"], 2), "strip", np.round(M["strip"], 2)); base = camera({"border": 5.0}); rows = {}
R = dataclasses.replace
for e in sys.argv[1].split(","):
    nd, sg, meta, grid = pickle.load(open(NETS / f"as_pushed_{e}.pkl", "rb")); bed, role = sg["bed"].to_numpy(), sg["role"].to_numpy(); every = np.ones(len(sg), bool); trees = (bed <= 1) & (role != 7) & (role != 10); drawn_only = role <= 1
    for name, k, cam, scan in (("all", every, base, None), ("trees alone", trees, base, None), ("drawn alone", drawn_only, base, None), ("at rest", every, base, 0.0), ("no speckle", every, R(base, speckle_cv=1e-6), None), ("no gaps", every, R(base, gaps=None), None), ("no overlap", every, R(base, overlap_b=0.0), None), ("drawn, rest, no speckle", drawn_only, R(base, speckle_cv=1e-6), 0.0), ("smoother", every, R(base, smooth_px=1.0), None)):
        try:
            made = (nd, sg[k].reset_index(drop=True), meta, grid); one = scene.build_scene(*made[:3], surfaces.from_layer_grid(grid), cam, (0.0, 0.0)); pic = as_print(acquire.acquire(one, 7, Acquisition() if scan is None else Acquisition(motion=scan), slabs=("superficial",)).images["superficial"]); v = about(pic, "w"); rows.setdefault(name, []).append(v["walls"] + v["strip"][:4])
        except Exception as x:  # noqa: BLE001
            print(name, e, type(x).__name__, str(x)[:160])
for n, v in rows.items():
    print(f"{n:26s}", np.round(np.mean(v, 0), 2))
