"""What of the camera makes the walls of the larger vessels uneven: python walls_cam.py DESIGN.json NET,NET"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
from trunks import trunks
from strip import strip
design = json.loads(Path(sys.argv[1]).read_text()); x = {n: v[1] for n, v in design["vary"].items()}; _, base = split15(design, x)
V = {"as is": {}, "no gaps": {"gaps.looks": 0.05}, "speckle .3": {"speckle_cv": 0.3}, "no drift": {"motion.drift_um": 0.0}, "still, no gaps, speckle .2": {"motion.drift_um": 0.0, "gaps.looks": 0.05, "speckle_cv": 0.2}, "smooth .8": {"smooth_px": 0.8}, "background .5": {"display.local_background.0": 0.5}, "most .5": {"display.background_most": 0.5}, "white .2": {"display.white": 0.2}}
nets = {n: pickle.load(open(f"/dev/shm/look2/nets_32/{n}.pkl", "rb")) for n in sys.argv[2].split(",")}
def score(net, c):
    q = "/dev/shm/look2/w_tmp.png"; Image.fromarray(as_print(pictured(net, camera(c), 11))).save(q); a, w, _ = trunks(q); return [*w, *strip(q)[0][1:5]]
print("prints                      walls 1.29 1.72 1.60 | strip .49 .46 .585 .72")
for k, d in V.items():
    c = dict(base)
    for n, v in d.items():
        if n == "display.local_background.0": c["display.local_background"] = [v, c["display.local_background"][1]]
        else: c[n] = v
    r = np.mean([score(net, c) for net in nets.values()], 0); print(f"{k:28s}" + " ".join(f"{v:.2f}" for v in r[:3]) + " | " + " ".join(f"{v:.2f}" for v in r[3:]), flush=True)
for name, roles in (("no capillaries", (7, 8, 9, 10, 11)), ("no side trees", (2, 3)), ("kept alone", (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11))):
    cut = {n: (nd, sg[~sg.role.isin(roles)].reset_index(drop=True), meta, grid) for n, (nd, sg, meta, grid) in nets.items()}; r = np.mean([score(net, base) for net in cut.values()], 0); print(f"{name:28s}" + " ".join(f"{v:.2f}" for v in r[:3]) + " | " + " ".join(f"{v:.2f}" for v in r[3:]), flush=True)
