"""The groups of the larger vessels for the pictures of runs: python larger_of_runs.py FOLDER ... [--every SECONDS] -> FOLDER/larger.json (name -> {group: numbers}); and the prints -> prints_groups.json"""
import sys, json, os, time
sys.path.insert(0, "/dev/shm/look2")
import numpy as np
from larger import *
from larger import larger as trace
from counting import counted, ways_of
from st_width import widths
from forks import forks_of
N = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
PR = {"sac": f"{N}/look10_reader_kit/real/real_1.png", "sin": f"{N}/look10_reader_kit/real/real_2.png", "ter": f"{N}/controls_19/terheyden.png", "zhe": f"{N}/controls_19/zheng.png"}


def groups_of(raw):
    p, big, r, way, s = trace(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; v = counted(s, ways_of(s), m); away = nd.distance_transform_edt(~m) * UM; ring = (away > 0) & (away < 250); near = float(s[ring].sum() * UM * 1.12 / 1000 / (ring.sum() * UM**2 / 1e6)); f = forks_of(s); o, w, d = widths(raw)
    q = lambda k: np.percentile(w[k], (10, 50, 90)) if k.any() else [np.nan] * 3
    side, over = (v[9], v[12]), None
    return {"layout": [v[6], v[7], v[9], v[10], v[12], v[13], v[15], v[16]], "net": [v[0], v[1], v[2], v[4], v[5], near], "calibre along": [float(z) for z in (*q((d > .4) & (d < .9)), *q((d > .9) & (d < 1.5)), np.average(o[:, 0], weights=o[:, 3]) if len(o) else np.nan, np.median(np.abs(o[:, 0])) if len(o) else np.nan, np.average(o[:, 1], weights=o[:, 3]) if len(o) else np.nan)], "forks": [len(f) / 10.0, *(float(z) for z in (np.percentile(f[:, 0], (25, 50, 75)) if len(f) else [np.nan] * 3)), float(np.median(f[:, 1])) if len(f) else np.nan]}


LEAST = {"layout": [0.15] * 8, "net": [0.2, 0.3, 0.3, 5.0, 0.04, 0.4], "calibre along": [1.5, 2.0, 3.0, 1.5, 2.5, 4.0, 3.0, 2.5, 0.015], "forks": [0.5, 3.0, 3.0, 4.0, 5.0]}
if __name__ == "__main__":
    a = sys.argv[1:]; every = 0
    if "--every" in a: i = a.index("--every"); every = int(a[i + 1]); del a[i : i + 2]
    keep = "/dev/shm/look2/prints_groups.json"
    if not os.path.exists(keep):
        v = [groups_of(G(f)) for f in PR.values()]; json.dump({g: {"mean": np.mean([x[g] for x in v], 0).tolist(), "sd": np.maximum(np.std([x[g] for x in v], 0, ddof=1), LEAST[g]).tolist()} for g in LEAST}, open(keep, "w"), indent=1)
    while True:
        for folder in a:
            out = f"{folder}/larger.json"; got = json.load(open(out)) if os.path.exists(out) else {}; new = 0
            for f in sorted(os.listdir(folder)):
                n = f[:-4]
                if not f.endswith(".png") or n in got: continue
                try: got[n] = groups_of(G(f"{folder}/{f}")); new += 1
                except Exception as e: got[n] = {"failed": repr(e)}
            if new: json.dump(got, open(out + ".new", "w")); os.replace(out + ".new", out)
        if not every: break
        time.sleep(every)
