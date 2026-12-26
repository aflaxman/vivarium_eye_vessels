"""lift.py: the static noise of the deep slab lifted off zero, so that it is not cut: python lift.py SETTING.json EYES WORKERS 'JSON list of changes'"""
import sys, json, pickle, os, warnings; warnings.filterwarnings("ignore")
A = sys.argv[1:]; BASE, EYES, WORKERS = A[0], A[1].split(","), int(A[2]); TRY = json.loads(A[3])
sys.path[:0] = ["/dev/shm/look2"]; sys.argv = ["search16.py", "kKd", ",".join(EYES), "/dev/shm/look2/none.json", "1", "4", "1", "1"]
os.environ.setdefault("DISPLAY_X", "/dev/shm/look2/u7_f.json"); os.environ.setdefault("UPPER", "/dev/shm/look2/pkK"); os.environ["FROM"] = BASE
import numpy as np
import search16 as s
from multiprocessing import Pool
def job(a):
    more, e = a; x = s.start.copy()
    for n, v in more.items():
        if n in s.names: x[s.names.index(n)] = v
    k = s.displayed(pickle.load(open(f"kKd/{e}.pkl", "rb"))); u = np.asarray(s.get(f"{os.environ['UPPER']}/pk_{e}.png"), float)
    if "black" in more: k["black"] = more["black"]
    v = s.as_v(x)
    if "wide0" in more: v["wide"] = (more["wide0"], more.get("wide1", v["wide"][1]))
    _, p = s.shown(k, **v); p = np.asarray(p, float); m = s.more(p); m["under"] = np.array(s.under_wide.row(u, p), float)[:41]
    return s.asked(u, p), s.f.stats(u, p), float(p.mean()), float((p >= 250).mean()), s.grain(p), m
if __name__ == "__main__":
    with Pool(WORKERS) as pool: R = pool.map(job, [(d, e) for d in TRY for e in EYES], chunksize=1)
    show = [s.MI.index(s.mink.H.index(h)) for h in ("middle p50 pieces a mm2", "middle p60 pieces a mm2", "middle p60 holes a mm2", "middle p80 pieces a mm2", "middle p90 pieces a mm2", "middle p90 outline mm/mm2", "field p70 pieces a mm2", "field p90 pieces a mm2")]
    P = np.mean([m["mink"] for m in s.PM], 0); print("published shapes", " ".join(f"{P[i]:.1f}" for i in show))
    for i, d in enumerate(TRY):
        r = R[i * len(EYES):(i + 1) * len(EYES)]; o = s.score(r); each = np.nanmean([x[5]["each"] for x in r], 0); g = np.nanmean([x[5]["mink"] for x in r], 0)
        print(json.dumps(d), "all", round(o["all"], 3), " ".join(f"{k} {o[k]:.2f}" for k in ("inside", "rim", "outside", "slopes", "ring", "n95", "grain", "spectrum", "tiers", "greys", "chains", "centre", "raw", "under", "clusters", "each", "shape middle", "shape rim", "shape field", "grey level")), "| shapes", " ".join(f"{g[i]:.1f}" for i in show), "| ground", round(each[9], 3), "black", round(each[10], 3), "uneven", round(each[7], 3), flush=True)
