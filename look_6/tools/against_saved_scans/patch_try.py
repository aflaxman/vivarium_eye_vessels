"""patch_try.py EYES NAME=JSON ... : pictures of the networks U1 with the numbers of the middle's fit F1, more grey under wide vessels, the slabs 23 um higher and the "uneven" of every set -> /dev/shm/d/patch/NAME/pk_EYE{,_deep}.png."""
import json, os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from multiprocessing import Pool
from PIL import Image
import quick
F = json.load(open(os.environ.get("BASE", "/dev/shm/d/mid/f1.json"))); NETS = os.environ.get("NETS", "/dev/shm/d/unseen/U1/pk_*.pkl")
B = {k: v for k, v in F.items() if "." in k}; B["removal_noise"] = [F["level"], F["share"]]; B["removal_grey"] = 0.055
V = {s: ["ZEISS_IPL", -23.0] for s in ("slabs.deep.top", "slabs.superficial.bottom", "noise.0.bottom", "noise.1.top")}


def one(job):
    e, n, s = job; s = dict(s); more = s.pop("draw", {}); q = quick.Quick(NETS.replace("*", e), "plex_3mm_export", int(e), {**V, **s}); im = q.draw({**B, **more}); d = f"/dev/shm/d/patch/{n}"; os.makedirs(d, exist_ok=True)
    for slab, t in (("superficial", ""), ("deep", "_deep")): Image.fromarray(im[slab]).save(f"{d}/pk_{e}{t}.png")


if __name__ == "__main__":
    jobs = [(e, a.split("=", 1)[0], json.loads(a.split("=", 1)[1])) for a in sys.argv[2:] for e in sys.argv[1].split(",")]
    with Pool(int(os.environ.get("JOBS", 2))) as pool: pool.map(one, jobs, chunksize=1)
