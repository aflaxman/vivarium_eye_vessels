"""python neigh_runs.py FOLDER WORKER WORKERS -> NAME.nb.json; python neigh_runs.py table FOLDER; python neigh_runs.py prints -> prints_nb.json"""
import sys, json
sys.path[:0] = ["/dev/shm/look2"]
from pathlib import Path
import numpy as np
from collections import defaultdict
from neighbours2 import fine, G, E

pick = lambda v: [v[3 * i + 1] for i in range(3, 14)] + [v[3 * i + 2] for i in range(3, 14)]
if __name__ == "__main__":
    if sys.argv[1] == "prints":
        from larger_of_runs import PR
        v = np.array([pick(fine(G(f))) for f in PR.values()]); json.dump({"neighbours": {"mean": v.mean(0).tolist(), "sd": np.maximum(v.std(0, ddof=1), .05).tolist()}}, open("/dev/shm/look2/prints_nb.json", "w")); print(np.round(v.mean(0), 2))
    elif sys.argv[1] == "table":
        t = json.load(open("/dev/shm/look2/prints_nb.json"))["neighbours"]; m, sd = np.array(t["mean"]), np.array(t["sd"]); got = defaultdict(list)
        for p in Path(sys.argv[2]).glob("*.nb.json"): got[p.name.split(".")[0].rsplit("_", 1)[0]].append(json.loads(p.read_text())["neighbours"])
        print("um from  " + "".join(f"{q:6d}" for q in E[3:14]) + "  |  steep"); print(f"{'prints':9s}" + "".join(f"{q:6.2f}" for q in m[:11]) + " | " + "".join(f"{q:5.2f}" for q in m[11:]))
        for k, v in sorted(got.items()): a = np.mean(v, 0); print(f"{k:9s}" + "".join(f"{q:6.2f}" for q in a[:11]) + " | " + "".join(f"{q:5.2f}" for q in a[11:]) + f"   off {np.sqrt(np.mean(((a - m) / sd)[:11] ** 2)):.2f} {np.sqrt(np.mean(((a - m) / sd)[11:] ** 2)):.2f}  ({len(v)})")
    else:
        folder, worker, workers = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
        for i, p in enumerate(sorted(q for q in folder.glob("*.png") if not q.name.endswith(".export.png"))):
            r = p.with_suffix(".nb.json")
            if i % workers == worker and not r.exists(): r.write_text(json.dumps({"neighbours": pick(fine(G(p)))}))
