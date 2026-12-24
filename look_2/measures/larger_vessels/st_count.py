"""Counts of the larger vessels: prints by their traces, ours by geometry: python st_count.py FOLDER [LEAST LUMEN] [--show OUT.png NAMES EYES]"""
import sys, json, glob, os
sys.path.insert(0, "/dev/shm/look2")
import numpy as np
from structure import *
from larger import larger, G, REF, at_the_tissue
from outline import middle_of
from skimage.draw import polygon
N = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
PR = {"sac": f"{N}/look10_reader_kit/real/real_1.png", "sin": f"{N}/look10_reader_kit/real/real_2.png", "ter": f"{N}/controls_19/terheyden.png", "zhe": f"{N}/controls_19/zheng.png"}


def of_picture(path):
    raw = G(path); p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; return s, m, counted(s, ways_of(s), m)


def of_field(f, least=13.5):
    q = np.load(f); s = traced(q["x"], q["y"], q["a"], q["b"], q["lum"], q["kind"], least); n = s.shape[0]; o = q["outline"]; r, c = polygon((1.5 - o[:, 1]) * 200 - 0.5, (o[:, 0] + 1.5) * 200 - 0.5, s.shape); m = np.zeros(s.shape, bool); m[r, c] = True
    from larger import pruned
    s = pruned(s, 100.0); return s, m, counted(s, ways_of(s), m)


if __name__ == "__main__":
    folder = sys.argv[1]; least = float(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else 13.5
    keep = "/dev/shm/look2/prints_larger.json"
    if not os.path.exists(keep): json.dump({k: [float(q) for q in of_picture(f)[2]] for k, f in PR.items()}, open(keep, "w"))
    pr = np.array(list(json.load(open(keep)).values())); mean, sd = pr.mean(0), pr.std(0, ddof=1)
    print(f"{'':18s}" + " ".join(f"{q[:11]:>11s}" for q in NAMES)); print(f"{'prints':18s}" + " ".join(f"{q:11.2f}" for q in mean)); print(f"{'sd':18s}" + " ".join(f"{q:11.2f}" for q in sd))
    got = {}
    for f in sorted(glob.glob(f"{folder}/*.npz")):
        n, e = os.path.basename(f)[:-4].rsplit("_", 1); got.setdefault(n, []).append(of_field(f, least)[2])
    for n, v in got.items():
        v = np.array(v); print(f"{n:15s}{len(v):2d} " + " ".join(f"{q:11.2f}" for q in np.nanmean(v, 0)))
