"""search_rules.py OUT.json [SCANS] : the numbers of the methods without learning, set on the scans 0 to SCANS - 1 of
every development eye in the physics of the test (data/dev_held): the best mean score in the region "under", with one
threshold for all scans. Prints how the best of each kind of method does."""
import json, os, sys, time
import numpy as np
from multiprocessing import Pool
import data, rules
from score import Region, score

SCANS = int(sys.argv[2]) if len(sys.argv) > 2 else 4
KEPT = {}


def curve(job):
    i, q, sets = job
    if (i, q) not in KEPT:
        s = data.Scans("dev_held"); t = data.truth_of(s.eyes[i]); shown = s.shown(i, q); KEPT[i, q] = (np.asarray(s.volumes[i, q]), Region(t["vessel"], shown, t["under"]))
    v, region = KEPT[i, q]
    return [score(region.counts(rules.answer(v, n))) for n in sets]


if __name__ == "__main__":
    eyes = len(data.Scans("dev_held").eyes); jobs = [(i, q) for i in range(eyes) for q in range(SCANS)]; asked = [0]
    pools = [Pool(1) for _ in range(int(os.environ.get("JOBS", 3)))]

    def ask(sets):
        if not sets: return []
        asked[0] += len(sets); got = [pools[k % len(pools)].apply_async(curve, ((*j, sets),)) for k, j in enumerate(jobs)]
        c = np.array([g.get() for g in got]); return c.mean(0).max(1).tolist()

    t = time.time(); found = {}
    kinds = {"no removal of the false signal": [{"above": "none"}, {"above": "none", "line": "2d", "peak": 0.85}]} if os.environ.get("KINDS") else {}
    best, numbers = rules.search(ask, say=lambda s: print(round(time.time() - t), "s", s, flush=True))
    c = np.array([p.apply_async(curve, ((*j, [numbers]),)).get()[0] for j, p in zip(jobs, pools * len(jobs))]).mean(0); level = int(c.argmax()) + 1
    json.dump({"numbers": numbers, "threshold": level, "score_on_development": best, "scans": SCANS, "asked": asked[0], "seconds": round(time.time() - t)}, open(sys.argv[1], "w"), indent=1); print(best, numbers, "threshold", level)
