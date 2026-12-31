"""net_beds.py IN_PATTERN OUT EYES BED:ROLE=FACTOR ... : the lumen area of all pieces of a bed and role (role "*": every role) of finished networks multiplied by FACTOR (0 takes the pieces away). A trial on finished networks (pickles): what does the second, fainter net of the deep picture add to it?"""
import os, pickle, sys
import numpy as np
from multiprocessing import Pool


def one(job):
    e, pattern, out, rules = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); sg = sg.copy(); bed, role = sg["bed"].to_numpy(), sg["role"].to_numpy(); r = sg["radius"].to_numpy(float).copy(); keep = np.ones(len(sg), bool)
    for b, k, f in rules:
        m = (bed == b) & (np.ones(len(sg), bool) if k == "*" else role == int(k))
        if f > 0: r[m] *= np.sqrt(f)
        else: keep &= ~m
    sg["radius"] = r.astype(sg["radius"].dtype); sg = sg[keep].reset_index(drop=True); pickle.dump((nd, sg, meta, grid), open(f"{out}/pk_{e}.pkl", "wb")); return e, int((~keep).sum())


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]; rules = [(int(a.split(":")[0]), a.split(":")[1].split("=")[0], float(a.split("=")[1])) for a in sys.argv[4:]]; os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: print(pool.map(one, [(int(e), pattern, out, rules) for e in eyes.split(",")], chunksize=1))
