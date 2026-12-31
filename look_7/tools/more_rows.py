"""more_rows.py OUT.npz [NAME=@FOLDER ...] : a third part of the loss of the joint fit: how the lines change from the outline of the dark middle outwards (rimward.py) and how strong and wide they are (thick.py), in both layers. One row a version (mean over its pictures). Without versions: the saved scans, mean, spread, count -> OUT. /opt/vml."""
import glob, os, sys, warnings
warnings.filterwarnings("ignore"); S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
import rimward as M
import thick as T
LEAVE = T.LEAVE


def one(f):
    slab = "de" if f.endswith("_deep.png") else "su"; r = {}
    try:
        v = M.one(f)
        for (lo, hi), row in zip(zip(M.BINS[:-1], M.BINS[1:]), v):
            for w, x in zip(M.WHAT, row):
                if w != "piece um": r[f"{slab} rimward {w.replace(' ', '_')} {lo}"] = x
    except Exception: pass
    try: r.update({f"{slab} thick {k.replace(' ', '_')}": x for k, x in T.one(f).items()})
    except Exception: pass
    return r


def table(rs): names = list(dict.fromkeys(k for r in rs for k in r)); return names, np.array([[r.get(k, np.nan) for k in names] for r in rs], float)


if __name__ == "__main__":
    out = sys.argv[1]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        if len(sys.argv) == 2:
            R = S + "/real/aroma_open/"; fs = [f for f in sorted(glob.glob(R + "good*_deep.png") + glob.glob(R + "good*_superficial.png")) if not any(k in f for k in LEAVE)]; names, V = table(pool.map(one, fs, chunksize=2)); np.savez(out, names=np.array(names), mean=np.nanmean(V, 0), spread=np.nanstd(V, 0, ddof=1), count=np.isfinite(V).sum(0))
        else:
            vs = [a.split("=@") for a in sys.argv[2:]]; fs = [(n, f) for n, p in vs for f in sorted(glob.glob(p + "/pk_*.png"))]; got = pool.map(one, [f for _, f in fs], chunksize=4); names, V = table(got); names0 = np.array([n for n, _ in fs]); np.savez(out, versions=np.array([n for n, _ in vs]), names=np.array(names), v=np.array([np.nanmean(V[names0 == n], 0) for n, _ in vs]))
