"""first_large.py: the deep picture enlarged to 1,024 pixels before its display cuts it to black, in the place of after it: python first_large.py SETTING.json EYES WORKERS"""
import sys, json, pickle, os, warnings, dataclasses; warnings.filterwarnings("ignore")
A = sys.argv[1:]; BASE, EYES, WORKERS = A[0], A[1].split(","), int(A[2])
sys.path[:0] = ["/dev/shm/look2"]; sys.argv = ["search16.py", "kKd", ",".join(EYES), "/dev/shm/look2/none.json", "1", "4", "1", "1"]
os.environ.setdefault("DISPLAY_X", "/dev/shm/look2/u7_f.json"); os.environ.setdefault("UPPER", "/dev/shm/look2/pkK"); os.environ["FROM"] = BASE
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import lab4, lab5, search16 as s
from multiprocessing import Pool
acq = lab4.acquire; grey0, exported0, print0 = acq.grey_levels, acq.exported, lab4.as_print
MODE = [""]
def grey(p, b, w, g=1., l=256):
    if MODE[0] == "": return grey0(p, b, w, g, l)
    im = Image.fromarray(np.asarray(p, np.float32), mode="F").resize((1024, 1024), Image.BICUBIC if MODE[0] == "cubic" else Image.BILINEAR); return grey0(np.asarray(im, float), b, w, g, l)
def exported(p, *a, **k): return exported0(p, *a, **k) if MODE[0] == "" else p
def as_print(e):
    if MODE[0] == "": return print0(e)
    im = Image.fromarray(np.asarray(e).astype(np.uint8)); im = im.resize((333, 333), Image.LANCZOS).resize((300, 300), Image.LANCZOS); return np.asarray(im)
def job(a):
    mode, more, e = a; MODE[0] = mode; acq.grey_levels = grey; acq.exported = exported; lab4.as_print = as_print
    x = s.start.copy()
    for n, v in more.items(): x[s.names.index(n)] = v
    k = s.displayed(pickle.load(open(f"kKd/{e}.pkl", "rb"))); u = np.asarray(s.get(f"{os.environ['UPPER']}/pk_{e}.png"), float); _, p = s.shown(k, **s.as_v(x)); p = np.asarray(p, float); m = s.more(p); m["under"] = np.array(s.under_wide.row(u, p), float)[:41]
    return s.asked(u, p), s.f.stats(u, p), float(p.mean()), float((p >= 250).mean()), s.grain(p), m
if __name__ == "__main__":
    TRY = [("", {}), ("cubic", {}), ("linear", {}), ("cubic", {"smooth": .4}), ("cubic", {"smooth": .4, "local0": .6}), ("cubic", {"noffset": 0.})]
    with Pool(WORKERS) as pool: R = pool.map(job, [(m, d, e) for m, d in TRY for e in EYES], chunksize=1)
    show = [s.MI.index(s.mink.H.index(h)) for h in ("middle p50 pieces a mm2", "middle p60 pieces a mm2", "middle p60 holes a mm2", "middle p80 pieces a mm2", "middle p90 pieces a mm2", "middle p90 outline mm/mm2", "field p70 pieces a mm2", "field p90 pieces a mm2")]
    P = np.mean([m["mink"] for m in s.PM], 0); print("published shapes", " ".join(f"{P[i]:.1f}" for i in show))
    for i, (m, d) in enumerate(TRY):
        r = R[i * len(EYES):(i + 1) * len(EYES)]; o = s.score(r); each = np.nanmean([x[5]["each"] for x in r], 0); g = np.nanmean([x[5]["mink"] for x in r], 0)
        print((m or "after") + str(d), "all", round(o["all"], 3), " ".join(f"{k} {o[k]:.2f}" for k in ("inside", "rim", "outside", "slopes", "ring", "n95", "grain", "spectrum", "tiers", "greys", "chains", "centre", "raw", "clusters", "each", "shape middle", "shape rim", "shape field", "grey level")), "| shapes", " ".join(f"{g[i]:.1f}" for i in show), "| ground", round(each[9], 3), "uneven", round(each[7], 3), flush=True)
