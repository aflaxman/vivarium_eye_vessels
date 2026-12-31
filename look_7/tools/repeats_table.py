"""repeats_table.py NAME=FOLDER ... : what repeats and what changes between two scans of an eye (repeats_noise.one), the saved pairs first, then the pairs pk_EYE_0, pk_EYE_1 of every folder; both slabs. env JOBS."""
import glob, os, re, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
from repeats_noise import one

PAIRS = (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025")); KEYS = ("level", "size", "rowx", "coly", "along", "across", "S", "N"); KEPT = "/dev/shm/d/fit/repeats_rows_saved.npz"


def jobs_of(name, folder):
    if name == "saved": R = S + "/real/aroma_open/"; return [(R + a + "_superficial.png", R + a + "_deep.png", R + b + "_superficial.png", R + b + "_deep.png") for a, b in PAIRS]
    eyes = sorted({re.search(r"pk_(\d+)_0_deep", f).group(1) for f in glob.glob(folder + "/pk_*_0_deep.png")}); return [tuple(f"{folder}/pk_{e}_{q}{t}.png" for q in "01" for t in ("", "_deep")) for e in eyes]


def quiet(job):
    import warnings
    with warnings.catch_warnings(): warnings.simplefilter("ignore"); return one(job)


if __name__ == "__main__":
    given = [("saved", None)] + [tuple(a.split("=", 1)) for a in sys.argv[1:]]; jobs = [(name, slab, (slab, *j)) for name, folder in given for slab in ("deep", "up") for j in jobs_of(name, folder)]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: got = pool.map(quiet, [j[2] for j in jobs], chunksize=1)
    T = {(name, slab): {k: np.array([g[k] for (n, s, _), g in zip(jobs, got) if (n, s) == (name, slab)]) for k in KEYS} for name, _ in given for slab in ("deep", "up")}
    f = lambda v, n=2: " ".join(f"{z:5.{n}f}" for z in v); bands = [0, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    for slab in ("deep", "up"):
        s = T["saved", slab]; print(f"== {slab}: share of change by brightness (7 classes) | along x, lags 1-4 | along y, lags 1-4")
        for name, _ in given: r = T[name, slab]; print(f"{name:10s}", f((r["size"] / r["level"]).mean(0)), "|", f(r["rowx"].mean(0)[:4]), "|", f(r["coly"].mean(0)[:4]))
        print("   power against the saved pairs, wavelengths 333 143 91 77 67 59 53 47 41 36 31 27 um")
        for name, _ in given[1:]: r = T[name, slab]; print(f"{name:10s} repeats", f((r["S"].mean(0) / s["S"].mean(0))[bands]), "\n" + " " * 11 + "changes", f((r["N"].mean(0) / s["N"].mean(0))[bands]), "\n" + " " * 11 + "all    ", f(((r["S"] + r["N"]).mean(0) / (s["S"] + s["N"]).mean(0))[bands]))
        c = lambda r: (r["S"] / (r["S"] + r["N"])).mean(0)[bands]; print("   share that repeats"); print(f"{'saved':10s}        ", f(c(s)))
        for name, _ in given[1:]: print(f"{name:10s}        ", f(c(T[name, slab])))
