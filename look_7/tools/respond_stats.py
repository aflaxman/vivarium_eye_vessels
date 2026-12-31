"""respond_stats.py FOLDER EYES OUT.npz NAMES : the statistics of the pictures of respond.py (own process: texture.py stands in /opt/vml)."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from multiprocessing import Pool
import texture
import evenness
folder, eyes, out, names = sys.argv[1:5]; eyes = eyes.split(","); J = int(os.environ.get("JOBS", 3))


def stats(name):
    files = [f"{folder}/{name}_{e}.png" for e in sorted(eyes)]; t = [texture.one(f) for f in files]; o = [evenness.one(f) for f in files]; return list(t[0][0]) + ["even " + k for k in o[0]], np.concatenate([np.array([x[1].mean(0) for x in t]), np.array([list(q.values()) for q in o])], 1)


if __name__ == "__main__":
    names = names.split(","); ask = ["base"] + [n + s for n in names for s in "+-"]
    with Pool(J, initializer=os.setsid) as pool: got = pool.map(stats, ask, chunksize=1)
    np.savez(out, stats=np.array(got[0][0]), names=np.array(names), base=got[0][1], plus=np.array([g[1] for g in got[1::2]]), minus=np.array([g[1] for g in got[2::2]])); print("measured", len(got), flush=True)
