"""The same nets with other lumens of the side trees: python relumen.py OUTFOLDER WORKER WORKERS"""
import os, sys, json, pickle
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_e")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from search15 import *
ZA = json.load(open("/dev/shm/look2/za_split.json")); OUT = Path(sys.argv[1]); OUT.mkdir(exist_ok=True); w, ws = int(sys.argv[2]), int(sys.argv[3])
CASES = {"a": (0.0298, 2.55, 5.36, 1.0), "b": (0.0200, 2.55, 6.4, 1.0), "c": (0.0130, 2.55, 7.4, 1.0), "d": (0.0298, 2.55, 5.36, 1.15), "e": (0.0200, 2.55, 6.4, 1.15)}  # beyond, law, widest, factor of the drawn vessels
jobs = [(c, n, e) for e in (105, 107, 110, 112) for n in ("o40",) for c in CASES]
for i, (c, n, e) in enumerate(jobs):
    if i % ws != w or (OUT / f"{c}{n}_{e}.png").exists(): continue
    net = pickle.load(open(f"/dev/shm/look2/nets_e/{n}_{e}.pkl", "rb")); s = net[1].copy(); beyond, law, widest, drawn = CASES[c]; cap = net[2]["traits"]["lumen"] if "lumen" in net[2]["traits"] else 5.0; role = s["role"].to_numpy(); lum = 2000 * s["radius"].to_numpy(); k = np.isin(role, (2, 3)); end = 1.08 * cap
    if i == w: print("capillary lumen", cap)
    t = np.maximum((np.maximum(lum[k], end) / end) ** 2.55 - 1, 0) * 0.0298; new = np.minimum(end * (1 + t / beyond) ** (1 / law), widest * cap); lum[k] = np.maximum(new, lum[k] * 0 + end * 0.9); d = np.isin(role, (0, 1)); lum[d] *= drawn; s["radius"] = lum / 2000
    pic = as_print(pictured((net[0], s, net[2], net[3]), camera(ZA["c"]), 7000 + e)); Image.fromarray(pic).save(OUT / f"{c}{n}_{e}.png"); print(c, n, e, flush=True)
