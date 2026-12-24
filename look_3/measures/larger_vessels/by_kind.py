"""Groups by the first part of the names of a folder: python by_kind.py FOLDER [GROUP,GROUP full]"""
import sys, json
sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
from pathlib import Path
import numpy as np
from fit33 import targets_33
from fit14_parts import rms
np.set_printoptions(linewidth=200, suppress=True, precision=3); m, sd, groups = targets_33(); got = {}
for p in sorted(q for q in Path(sys.argv[1]).glob("*_*.json") if ".more." not in q.name):
    q = p.with_name(p.stem + ".more.json")
    if not q.exists(): continue
    r, b = json.loads(p.read_text())["numbers"], json.loads(q.read_text()); r.update(b); got.setdefault(p.stem.split("_")[0], {})[p.stem.split("_")[1]] = r
kinds = list(got); eyes = sorted(set.intersection(*[set(v) for v in got.values()])); print(len(eyes), "eyes", eyes); print(f"{'group':15s}" + "".join(f"{k:>16s}" for k in kinds) + "    (each eye, mean eye)"); tot = {k: [[], []] for k in kinds}
for g in groups:
    row = f"{g:15s}"
    for k in kinds:
        v = [np.array(got[k][e].get(g, [np.nan] * len(m[g])), float) for e in eyes]; one = float(np.nanmean([rms((q - m[g]) / sd[g]) for q in v])); mean = rms((np.nanmean(v, 0) - m[g]) / sd[g]); tot[k][0].append(one); tot[k][1].append(mean); row += f"{one:9.2f}{mean:7.2f}"
    print(row)
print(f"{'mean':15s}" + "".join(f"{np.nanmean(tot[k][0]):9.2f}{np.nanmean(tot[k][1]):7.2f}" for k in kinds))
for g in (sys.argv[2].split(",") if len(sys.argv) > 2 else []):
    print(g, "\n   prints", np.round(m[g], 3)); [print(f"   {k:7s}", np.round(np.nanmean([np.array(got[k][e][g], float) for e in eyes], 0), 3)) for k in kinds]
