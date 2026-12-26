"""A second, fainter population of lines in the deep picture, made of the flow of the same eye turned by 180 degrees and mirrored: how the groups of search16 answer: python second.py SETTING.json EYES WORKERS"""
import sys, json, pickle, os, warnings; warnings.filterwarnings("ignore")
A = sys.argv[1:]; BASE, EYES, WORKERS = A[0], A[1].split(","), int(A[2])
sys.path[:0] = ["/dev/shm/look2"]; sys.argv = ["search16.py", "kKd", ",".join(EYES), "/dev/shm/look2/none.json", "1", "4", "1", "1"]
os.environ.setdefault("DISPLAY_X", "/dev/shm/look2/u7_f.json"); os.environ.setdefault("UPPER", "/dev/shm/look2/pkK"); os.environ["FROM"] = BASE
import numpy as np
from scipy import ndimage as nd
import search16 as s
from multiprocessing import Pool
TRY = [(0., 0.), (.15, 0.), (.3, 0.), (.45, 0.), (.6, 0.), (.3, -.10), (.45, -.15)]   # share of the second population, change of the first
def job(a):
    w, d, e = a; k = s.displayed(pickle.load(open(f"kKd/{e}.pkl", "rb"))); F = k["raw flow"].astype(float); near = nd.gaussian_filter(F, 6.); near = np.clip(near / np.percentile(near, 60), 0, 1); G = F[::-1, :] if int(e) % 2 else F[:, ::-1]
    q = dict(k); q["raw flow"] = F * (1 + d) + w * G * (near > .5); q["flow"] = q["raw flow"]; u = np.asarray(s.get(f"{os.environ['UPPER']}/pk_{e}.png"), float); _, p = s.shown(q, **s.as_v(s.start)); p = np.asarray(p, float); m = s.more(p); m["under"] = np.array(s.under_wide.row(u, p), float)[:41]
    return s.asked(u, p), s.f.stats(u, p), float(p.mean()), float((p >= 250).mean()), s.grain(p), m
if __name__ == "__main__":
    with Pool(WORKERS) as pool:
        R = pool.map(job, [(w, d, e) for w, d in TRY for e in EYES], chunksize=1)
    for i, (w, d) in enumerate(TRY):
        r = R[i * len(EYES):(i + 1) * len(EYES)]; o = s.score(r); each = np.nanmean([x[5]["each"] for x in r], 0); g = np.nanmean([s.np.array(x[5]["mink"]) for x in r], 0)
        print(f"w {w} d {d}", "all", round(o["all"], 3), " ".join(f"{k} {o[k]:.2f}" for k in ("inside", "rim", "outside", "slopes", "ring", "n95", "grain", "spectrum", "tiers", "greys", "chains", "centre", "raw", "clusters", "each", "shape middle", "shape rim", "shape field", "grey level")), "| ground median", round(each[9], 3), "black", round(each[10], 3), "p90", round(each[11], 3), "free ends", round(each[2], 2), "uneven", round(each[7], 3), round(each[8], 3), flush=True)
