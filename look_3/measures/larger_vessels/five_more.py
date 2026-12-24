"""Threads that run on, long lines, pieces and closed holes of runs: python five_more.py FOLDER WORKER WORKERS [--stay S] -> NAME.five.json; python five_more.py prints -> prints_five.json"""
import sys, json, time, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2"]
from pathlib import Path
import numpy as np
from larger import G
import threads5, long_lines, betti


def five(raw):
    v, l, b = threads5.threads(raw), long_lines.of_picture(raw), np.array(betti.of_picture(raw)); lv = betti.LEVELS; at = lambda *t: [lv.index(q) for q in t]
    return {"run on": [float(q) for q in (*v[1:7], *v[9:11])], "at walls": [float(q) for q in v[11:14]], "long": [float(q) for q in l], "pieces": [float(b[i]) for i in at(0.24, 0.30, 0.36, 0.42, 0.54, 0.68)] + [float(np.log(b[20 + i])) for i in at(0.24, 0.30, 0.36, 0.42)], "closed": [float(b[10 + i]) for i in at(0.12, 0.18, 0.24, 0.30, 0.36)]}


FLOOR = {"long": [.004, .009, .014] * 5, "pieces": [6, 11, 12, 10, 5, 5, .3, .3, .25, .2], "closed": [9, 13, 13, 8, 3], "run on": [.018, .018, .018, .016, .016, .018, .35, .3], "at walls": [.025] * 3}
if __name__ == "__main__":
    if sys.argv[1] == "prints":
        from larger_of_runs import PR
        got = [five(G(f)) for f in PR.values()]; out = {g: {"mean": np.mean([v[g] for v in got], 0).tolist(), "sd": np.maximum(np.std([v[g] for v in got], 0, ddof=1), FLOOR[g]).tolist()} for g in got[0]}; Path("/dev/shm/look2/prints_five.json").write_text(json.dumps(out)); [print(g, np.round(v["mean"], 3), "sd", np.round(v["sd"], 3)) for g, v in out.items()]
    else:
        folder, worker, workers = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); stay = float(sys.argv[5]) if "--stay" in sys.argv else 0; until = time.time() + stay
        while True:
            did = 0
            for p in sorted(folder.glob("*.png")):
                r = p.with_suffix(".five.json")
                if p.name.endswith(".export.png") or r.exists() or not p.with_suffix(".json").exists() or sum(map(ord, p.name)) % workers != worker: continue
                r.write_text(json.dumps(five(G(p)))); did += 1
            if time.time() > until: break
            if not did: time.sleep(10)
