"""mean_follow.py saved [NAME=@FOLDER ...] : how far a line can be followed (follow.py) in one scan of a pair and in the mean of the two scans laid on each other (deep layer): what is there for good, with half of what changes. Pictures of saved pairs stay on this machine (/dev/shm/d/look/pm)."""
import glob, os, sys, warnings
warnings.filterwarnings("ignore"); S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from flick import PAIRS


def one(job):
    import follow, sn2d
    n, fs = job; u1, d1, u2, d2, dy, dx, use = sn2d.laid(fs); N = d1.shape[0]; yy, xx = np.mgrid[:N, :N].astype(float); b = nd.map_coordinates(d2, [yy + dy, xx + dx], order=1, mode="nearest"); m = np.where(use, (d1 + b) / 2, d1); os.makedirs("/dev/shm/d/look/pm", exist_ok=True); f = f"/dev/shm/d/look/pm/{n}_{abs(hash(fs[1])) % 10**9}.png"; Image.fromarray(np.clip(m, 0, 255).astype(np.uint8)).save(f); half = f[:-4] + "_b.png"; Image.fromarray(np.clip(np.where(use, b, d1), 0, 255).astype(np.uint8)).save(half)
    return n, follow.one(fs[1]), follow.one(half), follow.one(f)


if __name__ == "__main__":
    import follow
    R = S + "/real/aroma_open/"; J = []
    for k in sys.argv[1:]:
        if k == "saved": J += [("saved", [R + x + t for x in p for t in ("_superficial.png", "_deep.png")]) for p in PAIRS]
        else:
            n, f = k.split("=@"); J += [(n, [f"{f}/pk_{e}_{s}{t}.png" for s in (0, 1) for t in ("", "_deep")]) for e in sorted({os.path.basename(x).split("_")[1] for x in glob.glob(f + "/pk_*_1_deep.png")})]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = pool.map(one, J, chunksize=1)
    names = list(dict.fromkeys(g[0] for g in got)); print(f"{'':26s}" + "".join(f"{n:>30s}" for n in names)); print(f"{'':26s}" + "     one  laid 2nd  mean of 2 " * len(names))
    for i, q in enumerate(follow.NAMES): print(f"{q:26s}" + "".join("   " + "".join(f"{np.mean([g[k][i] for g in got if g[0] == n]):9.3f}" for k in (1, 2, 3)) for n in names))
