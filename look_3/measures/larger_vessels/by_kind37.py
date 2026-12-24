"""by_kind.py with the five groups and the neighbours: python by_kind37.py FOLDER [GROUP,GROUP full] [only=KIND,KIND]"""
import sys, json
sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
from pathlib import Path
import numpy as np
import fit37
from fit14_parts import rms
np.set_printoptions(linewidth=200, suppress=True, precision=3); m, sd, groups = fit37.targets(); t = json.load(open("/dev/shm/look2/prints_nb.json"))["neighbours"]; m["neighbours"], sd["neighbours"] = np.array(t["mean"]), np.array(t["sd"]); groups = groups + ["neighbours"]; got = {}; only = next((o[5:].split(",") for o in sys.argv[2:] if o.startswith("only=")), None)
for folder in sys.argv[1].split(","):
    for p in sorted(q for q in Path(folder).glob("*_*.json") if q.name.count(".") == 1):
        parts = [p.with_name(p.stem + s) for s in (".more.json", ".five.json", ".nb.json")]
        if not all(q.exists() for q in parts): continue
        r = json.loads(p.read_text())["numbers"]; [r.update(json.loads(q.read_text())) for q in parts]; k, e = p.stem.rsplit("_", 1)
        if only is None or k in only: got.setdefault(k, {})[e] = r
kinds = list(got); eyes = sorted(set.intersection(*[set(v) for v in got.values()])); print(len(eyes), "eyes", eyes); print(f"{'group':15s}" + "".join(f"{k:>14s}" for k in kinds) + "    (each eye, mean eye)"); tot = {k: [[], []] for k in kinds}
for g in groups:
    row = f"{g:15s}"
    for k in kinds:
        v = [np.array(got[k][e].get(g, [np.nan] * len(m[g])), float) for e in eyes]; one = float(np.nanmean([rms((q - m[g]) / sd[g]) for q in v])); mean = rms((np.nanmean(v, 0) - m[g]) / sd[g]); tot[k][0].append(one); tot[k][1].append(mean); row += f"{one:8.2f}{mean:6.2f}"
    print(row)
print(f"{'mean':15s}" + "".join(f"{np.nanmean(tot[k][0]):8.2f}{np.nanmean(tot[k][1]):6.2f}" for k in kinds))
for g in (sys.argv[2].split(",") if len(sys.argv) > 2 and "=" not in sys.argv[2] else []):
    print(g, "\n   prints", np.round(m[g], 3)); [print(f"   {k:7s}", np.round(np.nanmean([np.array(got[k][e][g], float) for e in eyes], 0), 3)) for k in kinds]
