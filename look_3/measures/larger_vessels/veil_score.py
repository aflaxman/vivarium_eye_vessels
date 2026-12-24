"""Scores of deep pictures with two groups more: the ground under upper vessels ("veil") and the marks inside the dark middle ("middle").
python veil_score.py measure FOLDER WORKER WORKERS   -> FOLDER_num/VARIANT_EYE.json
python veil_score.py table FOLDER VARIANT,VARIANT [all]"""
import json, os, sys, warnings; warnings.filterwarnings("ignore")
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_x"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from deep_more import PAIRS, more
yy, xx = np.mgrid[:300, :300]; CORNER = (yy < 45) & (xx < 45); OK = (np.hypot(yy - 150, xx - 150) > 75) & ~CORNER; E = (-.01, .05, .15, .3, .45, .6, .8, 1.01); W = ((0, .15), (.15, .3), (.3, .5), (.5, .75), (.75, 1.2)); R = ((20, 60), (60, 110), (110, 180), (180, 280), (280, 900))


def veil(u, d):
    u = u / np.percentile(u[OK], 99.5); w = d[OK].mean(); ks = [OK & (u > a) & (u <= b) for a, b in zip(E[:-1], E[1:])]; U = nd.gaussian_filter(u, 1.8); U = U / np.percentile(U[OK], 99.5); kk = [OK & (U > a) & (U <= b) for a, b in W]
    return [(d[k] <= 1).mean() for k in ks] + [np.percentile(d[k], 20) / w for k in ks] + [np.percentile(d[k], 40) / w for k in ks] + [d[k].mean() / w for k in kk] + [np.percentile(d[k], 20) / w for k in kk] + [np.percentile(d[k], 40) / w for k in kk] + [np.percentile(d[k], 97) / w for k in kk] + [(d[k] <= 1).mean() for k in kk]


def dark(d):
    d = d / 255.; m, um = middle(d); t = nd.distance_transform_edt(m) * um; w = np.percentile(d, 99.5); s = nd.gaussian_filter(d, .8); ks = [(t > a) & (t <= b) for a, b in R]
    return [(d[k] <= 1 / 255).mean() for k in ks] + [np.percentile(s[k], q) / w for q in (80, 97, 99.5) for k in ks]


FLOOR = {"veil": [.02] * 7 + [.02] * 7 + [.04] * 7 + [.04] * 5 + [.02] * 5 + [.04] * 5 + [.15] * 5 + [.02] * 5, "middle": [.03] * 5 + [.006] * 5 + [.012] * 5 + [.02] * 5}


def two_targets():
    keep = Path("/dev/shm/look2/veil_targets.json")
    if not keep.exists():
        v = np.array([veil(get(C + u), get(C + d)) for u, d in PAIRS.values()]); m = np.array([dark(get(C + d)) for _, d in PAIRS.values()]); keep.write_text(json.dumps({g: [np.nanmean(a, 0).tolist(), np.maximum(np.nanstd(a, 0, ddof=1), FLOOR[g]).tolist()] for g, a in (("veil", v), ("middle", m))}))
    return {g: [np.array(q) for q in v] for g, v in json.loads(keep.read_text()).items()}


if __name__ == "__main__" and sys.argv[1] == "measure":
    from PIL import Image
    from deep_search import numbers
    from cs_fit2 import rings
    f, worker, workers = Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); o = Path(str(f) + "_num"); o.mkdir(exist_ok=True)
    for i, p in enumerate(sorted(f.glob("*_deep.png"))):
        n = p.name[:-len("_deep.png")]; q = o / f"{n}.json"
        if i % workers != worker or q.exists(): continue
        up = f / f"{n}.png"; got = {**numbers(np.asarray(Image.open(p)), p), **more(str(up), str(p)), "rings": rings(p, "deep").tolist(), "veil": veil(get(up), get(p)), "middle": dark(get(p))}; q.write_text(json.dumps({g: np.asarray(v, float).tolist() for g, v in got.items()}))
elif __name__ == "__main__":
    from cs_fit2 import targets
    from deep_fit import rms
    m, sd, G = targets()["deep"]; T = two_targets(); m, sd = {**m, **{g: v[0] for g, v in T.items()}}, {**sd, **{g: v[1] for g, v in T.items()}}; G = G + ["veil", "middle"]; o = Path(sys.argv[2] + "_num"); K = sys.argv[3].split(","); got = {k: {p.stem.rsplit("_", 1)[1]: json.loads(p.read_text()) for p in o.glob(f"{k}_*.json")} for k in K}; eyes = sorted(set.intersection(*[set(v) for v in got.values()])); print(eyes); print(" " * 13 + "".join(f"{k:>7s}" for k in K)); A = {k: [[], []] for k in K}
    for g in G:
        r = f"{g:13s}"
        for k in K:
            q = [np.array(got[k][e][g], float) for e in eyes]; a = rms((np.nanmean(q, 0) - m[g]) / sd[g]); A[k][0].append(a); A[k][1].append(np.nanmean([rms((v - m[g]) / sd[g]) for v in q])); r += f"{a:7.2f}"
        print(r)
    print("mean eye     " + "".join(f"{np.mean(A[k][0]):7.2f}" for k in K)); print("each eye     " + "".join(f"{np.mean(A[k][1]):7.2f}" for k in K))
