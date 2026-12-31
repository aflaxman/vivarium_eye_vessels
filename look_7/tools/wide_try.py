"""wide_try.py EYES NAME=JSON ... : under_wide.py's table for pictures drawn at once (quick.py) from the networks U1 with the numbers of the middle's fit F1 and the slabs meeting 23 um higher, and with the numbers of every set beside. OUT=folder keeps the pictures."""
import json, os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import glob, numpy as np
from multiprocessing import Pool
from PIL import Image
import quick
from under_wide import NAMES, of_pair
F = json.load(open(os.environ.get("BASE", "/dev/shm/d/mid/f1.json"))); NETS = os.environ.get("NETS", "/dev/shm/d/unseen/U1/pk_*.pkl")
B = {k: v for k, v in F.items() if "." in k}
if "level" in F: B["removal_noise"] = [F["level"], F["share"]]
V = {s: ["ZEISS_IPL", -23.0] for s in ("slabs.deep.top", "slabs.superficial.bottom", "noise.0.bottom", "noise.1.top")}


def one(e):
    q = quick.Quick(NETS.replace("*", e), "plex_3mm_export", int(e), V); out = []
    for n, s in SETS:
        im = q.draw({**B, **s}); out.append(of_pair(im["superficial"].astype(float), im["deep"].astype(float)))
        if os.environ.get("OUT"):
            os.makedirs(os.environ["OUT"] + "/" + n, exist_ok=True)
            for slab, t in (("superficial", ""), ("deep", "_deep")): Image.fromarray(im[slab]).save(f"{os.environ['OUT']}/{n}/pk_{e}{t}.png")
    return out


SETS = [(a.split("=", 1)[0], json.loads(a.split("=", 1)[1])) for a in sys.argv[2:]]
if __name__ == "__main__":
    real = [f for f in sorted(glob.glob(S + "/real/aroma_open/*_superficial.png"))]; R = np.array([of_pair(*(np.asarray(Image.open(p).convert("L"), float) for p in (f, f.replace("superficial", "deep")))) for f in real])
    with Pool(int(os.environ.get("JOBS", 2))) as pool: got = np.array(pool.map(one, sys.argv[1].split(","), chunksize=1))
    print(f"{'':24s}{'real':>8s}{'sd':>8s}" + "".join(f"{n:>16s}" for n, _ in SETS))
    for j, n in enumerate(NAMES):
        m = np.median(R[:, j]); s = max((np.percentile(R[:, j], 75) - np.percentile(R[:, j], 25)) / 1.349, 1e-9); print(f"{n:24s}{m:8.3f}{s:8.3f}" + "".join(f"{np.median(got[:, i, j]):9.3f}{(np.median(got[:, i, j]) - m) / s:+6.1f} " for i in range(len(SETS))))
