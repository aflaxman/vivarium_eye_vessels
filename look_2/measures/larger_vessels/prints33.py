import sys, json
sys.path[:0] = ["/dev/shm/look2"]
from measure_runs import *
from larger_of_runs import PR, LEAST
v = [more_of(G(f)) for f in PR.values()]; least = {**LEAST, "rooted": [0.04, 0.3, 0.02, 6.0, 0.012], "rim line": [4.0, 6.0, 0.02, 1.2, 5.0, 0.03, 0.05, 2.5, 0.04]}
json.dump({g: {"mean": np.mean([x[g] for x in v], 0).tolist(), "sd": np.maximum(np.std([x[g] for x in v], 0, ddof=1), least[g]).tolist()} for g in least}, open("/dev/shm/look2/prints_groups33.json", "w"), indent=1)
for g in ("rooted", "rim line"): print(g, np.round(np.mean([x[g] for x in v], 0), 3), np.round(np.std([x[g] for x in v], 0, ddof=1), 3))
