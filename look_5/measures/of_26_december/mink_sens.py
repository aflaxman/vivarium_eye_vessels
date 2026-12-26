"""Which setting of the deep camera moves the shapes (mink.py): one setting at a time on kept scans: python mink_sens.py BASE.json EYES WORKERS OUT.txt"""
import sys, json, pickle, os, warnings; warnings.filterwarnings("ignore")
A = sys.argv[1:]; BASE, EYES, WORKERS, OUT = A[0], A[1].split(","), int(A[2]), A[3]
sys.path[:0] = ["/dev/shm/look2"]; sys.argv = ["search15.py", "kKd", ",".join(EYES), "/dev/shm/look2/none.json", "1", "4", "1", "1"]
os.environ.setdefault("DISPLAY_X", "/dev/shm/look2/u7_f.json"); os.environ.setdefault("UPPER", "/dev/shm/look2/pkK"); os.environ["FROM"] = BASE
import numpy as np
import search15 as s, mink
from multiprocessing import Pool
MOVES = [("smooth", .2), ("smooth", .8), ("slow", .3), ("slow", .7), ("fast", .45), ("fast", .85), ("local0", .5), ("local0", 1.), ("local1", 8.), ("local1", 22.), ("nscale", .8), ("nscale", 1.3), ("noffset", 0.), ("noffset", 5.), ("patch0", .15), ("patch1", 25.), ("rows", .08), ("rough", 1.), ("rough", 4.), ("grey", 0.), ("grey", .15), ("eat", 0.), ("halo0", .15), ("halo0", .3), ("gain", .8), ("gain", 1.3), ("more", .8), ("power", .5), ("sat", .5)]
def job(a):
    name, v, e = a; x = s.start.copy()
    if name: x[s.names.index(name)] = v
    k = s.displayed(pickle.load(open(f"kKd/{e}.pkl", "rb"))); _, p = s.shown(k, **s.as_v(x)); p = np.asarray(p, float); return mink.row(p), p.mean()
if __name__ == "__main__":
    P = np.array([mink.row(mink.get(b)) for a, b in mink.PAIRS.values()]); m = P.mean(0); sd = np.maximum(P.std(0, ddof=1), .04 * np.abs(m) + 1e-6)
    show = [mink.H.index(h) for h in ("middle p50 pieces a mm2", "middle p60 pieces a mm2", "middle p60 holes a mm2", "middle p80 pieces a mm2", "middle p90 pieces a mm2", "middle p95 pieces a mm2", "middle p90 share in pieces of 12 px and more", "middle p95 outline mm/mm2", "field p60 pieces a mm2", "field p70 pieces a mm2", "field p70 outline mm/mm2", "field p90 pieces a mm2", "rim p70 pieces a mm2", "rim p80 pieces a mm2")]
    use = [i for i, h in enumerate(mink.H) if "holes" not in h or " p50" in h or " p60" in h]; Z = lambda r: (r - m) / sd
    with Pool(WORKERS) as pool, open(OUT, "w") as f:
        jobs = [("", 0., e) for e in EYES] + [(n, v, e) for n, v in MOVES for e in EYES]; R = pool.map(job, jobs, chunksize=1)
        print("published".ljust(16), " ".join(f"{m[i]:7.2f}" for i in show), file=f)
        for j in range(0, len(jobs), len(EYES)):
            r = np.mean([a for a, _ in R[j:j + len(EYES)]], 0); g = np.mean([b for _, b in R[j:j + len(EYES)]]); z = Z(r)
            q = [np.sqrt(np.mean(np.clip(z[[i for i in use if mink.H[i].startswith(k)]], -5, 5) ** 2)) for k in mink.ZONES]
            print(f"{jobs[j][0]} {jobs[j][1]:g}".ljust(16), " ".join(f"{r[i]:7.2f}" for i in show), "| rms middle rim field", " ".join(f"{v:.2f}" for v in q), "| grey", f"{g:.1f}", file=f, flush=True)
