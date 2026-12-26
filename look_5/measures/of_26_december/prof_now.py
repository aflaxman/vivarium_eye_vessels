"""prof_now.py SETTING.json EYES: grey and grain of the deep dark middle by the distance from its rim, published pictures and the best setting of a search"""
import sys, json, pickle, os, warnings; warnings.filterwarnings("ignore")
A = sys.argv[1:]; BASE, EYES = A[0], A[1].split(",")
sys.path[:0] = ["/dev/shm/look2"]; sys.argv = ["search17.py", "kKd", ",".join(EYES), "/dev/shm/look2/none.json", "1", "4", "1", "1"]
os.environ.setdefault("DISPLAY_X", "/dev/shm/look2/u7_f.json"); os.environ.setdefault("UPPER", "/dev/shm/look2/pkK"); os.environ["FROM"] = BASE
import numpy as np
import search17 as s
from scipy import ndimage as nd
from lean import middle, CORNER, E as EDGE
def prof(p):
    p = np.asarray(p, float); m, um = middle(p / 255.); r = np.where(m, -nd.distance_transform_edt(m), nd.distance_transform_edt(~m)) * 10; ok = ~CORNER & (EDGE >= 5); t = p[(r > 150) & ok].mean(); h = p - nd.gaussian_filter(p, 6); o = []
    for a, b in ((-800, -450), (-450, -300), (-300, -200), (-200, -120), (-120, -60), (-60, 0), (0, 60), (60, 150)):
        w = (r > a) & (r <= b) & ok; o += [p[w].mean() / t, np.median(p[w]) / t, p[w].std() / t] if w.sum() > 60 else [np.nan] * 3
    return o
P = np.array([prof(s.get(b)) for a, b in s.PAIRS.values()]); x = s.start; Q = []
for e in EYES:
    k = s.displayed(pickle.load(open(f"kKd/{e}.pkl", "rb"))); _, p = s.shown(k, **s.as_v(x)); Q.append(prof(p))
Q = np.array(Q); K = np.array([prof(s.get(f"/dev/shm/look2/pkK/pk_{e}_deep.png")) for e in EYES])
print("ring um from the rim".ljust(22), " ".join(f"{a:>7}" for a in ("-800", "-450", "-300", "-200", "-120", "-60", "0", "60")))
for j, n in enumerate(("mean", "median", "spread")):
    for name, v in (("published", P), ("K", K), ("search", Q)): print((n + " " + name).ljust(22), " ".join(f"{q:7.3f}" for q in np.nanmean(v, 0)[j::3]))
print("published one by one, mean"); [print("  ", n.ljust(10), " ".join(f"{q:7.3f}" for q in v[0::3])) for n, v in zip(s.PAIRS, P)]
v = s.as_v(x); print({k: ([round(float(q), 3) for q in z] if isinstance(z, (list, tuple)) else round(float(z), 3)) for k, z in v.items()})
