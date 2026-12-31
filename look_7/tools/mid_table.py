"""mid_table.py CACHE.json NAME=DEEP_PATTERN,SUPERFICIAL_PATTERN:KEYS ... : one line a version: the deep dark middle by distance from its rim (black share, mean, spread, 90th over the lines' grey) and on what being black hangs (coefficients of single regressions, at 60 um). Medians over the eyes; the row 'real' is kept in CACHE.json."""
import glob, json, os, sys, warnings; warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
import middle_profile as A, middle_why as B
BINS = [0, 2, 4, 6, 7, 8]


def both(job): return job[0], A.one(job), B.one(job)[1]


def line(R):
    by = np.nanmedian(np.array([r[1]["by"] for r in R], float), 0); o = [np.median([r[2][k][1] for r in R]) for k in (("black", "pixel", ("upper pixel",)), ("black", "60 um", ("upper 30 um",)), ("black", "60 um", ("upper 100 um",)), ("black", "60 um", ("from rim",)))]; e = np.median([r[2][("black", "60 um", ("upper 100 um",))][0] for r in R])
    return [list(by[BINS, k]) for k in (2, 0, 1, 3)], o + [e]


if __name__ == "__main__":
    cache = sys.argv[1]; K = json.load(open(cache)) if os.path.exists(cache) else {}; jobs = []
    if "real" not in K: jobs += [("real", os.path.basename(f)[:7], f, f.replace("_deep", "_superficial")) for f in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png"))]
    for a in sys.argv[2:]:
        name, rest = a.split("=", 1); pats, keys = rest.rsplit(":", 1); deep, up = pats.split(","); jobs += [(name, k, deep.replace("*", k), up.replace("*", k)) for k in keys.split(",")]
    with Pool(int(os.environ.get("JOBS", 3))) as p: R = p.map(both, jobs, chunksize=1)
    for n in dict.fromkeys(j[0] for j in jobs): K[n] = line([r for r in R if r[0] == n])
    json.dump(K, open(cache, "w")); names = ["real"] + list(dict.fromkeys(j[0] for j in jobs if j[0] != "real")); heads = ["0-40", "80-120", "160-200", "250-300", "300-400", "400-600"]
    for i, w in enumerate(("black share", "mean", "spread", "90th")): print(f"{w:12s}" + "".join(f"{h:>9s}" for h in heads)); [print(f"  {n:10s}" + "".join(f"{x:9.3f}" for x in K[n][0][i])) for n in names]
    print("black on     upper px   upper 30  upper 100  from rim  explained by upper 100"); [print(f"  {n:10s}" + "".join(f"{x:10.3f}" for x in K[n][1])) for n in names]
