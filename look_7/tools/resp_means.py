"""resp_means.py : the layout experiment (respond_layout.py, /dev/shm/d/lay/resp: 96 runs of two scans, the camera factors mirrored in the second) read on the MEANS of the two scans of a run: numbers of all_stats.py -> /dev/shm/d/fit/resp_means.npz; `table` prints the half effects of the 24 layout factors, in spreads of the five saved means."""
import json, os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
D = "/dev/shm/d/lay/resp"


def one(r):
    import warnings; warnings.simplefilter("ignore")
    from repeats_mean import one as mean
    mean((".", tuple(f"{D}/r_{r}_{q}{t}.png" for q in "01" for t in ("", "_deep")), "/dev/shm/d/real_means/resp"))


if __name__ == "__main__":
    d = json.load(open(D + "/design.json")); n = len(d["signs"])
    if sys.argv[1] == "make":
        with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, range(n), chunksize=2)
    else:
        z = np.load("/dev/shm/d/fit/resp_means.npz", allow_pickle=True); s = np.load("/dev/shm/d/fit/mean_saved.npz", allow_pickle=True); names = z["names"].tolist(); layout = [k for k in d["names"] if not k.startswith("cam ")]; col = [d["names"].index(k) for k in layout]
        run = [int(str(f).split("/")[-1].split("_")[1]) for f in z["files"]]; eyes = sorted(set(d["eye"])); X = np.array([[1.0 * (d["eye"][r] == e) for e in eyes] + [d["signs"][r][c] for c in col] for r in run]); want = sys.argv[2:]
        print(f"{'':30s}{'saved':>8s}{'mean':>8s}" + "".join(f"{k[:7]:>8s}" for k in layout))
        for w in want:
            i = names.index(w); y = z["v"][:, i]; ok = np.isfinite(y); b, *_ = np.linalg.lstsq(X[ok], y[ok], rcond=None); res = y[ok] - X[ok] @ b; se = np.sqrt((res**2).sum() / (ok.sum() - X.shape[1]) * np.linalg.inv(X[ok].T @ X[ok]).diagonal())[len(eyes):]; e = b[len(eyes):]; j = s["names"].tolist().index(w); m = s["v"][:, j].mean()
            print(f"{w:30s}{m:8.3f}{b[:len(eyes)].mean():8.3f}" + "".join((f"{v:8.3f}" if abs(v) > 2 * q else f"{'.':>8s}") for v, q in zip(e, se)))
