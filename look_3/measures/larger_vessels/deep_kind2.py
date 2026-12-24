"""python deep_kind.py FOLDER[,FOLDER] [GROUP,GROUP full]: the deep pictures of whole fields by the groups of the deep fit"""
import json, sys
sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
from pathlib import Path
import numpy as np
from deep_fit import rms
from cs_fit2 import targets as _t
targets = lambda: _t()["deep"]
np.set_printoptions(linewidth=200, suppress=True, precision=3); m, sd, groups = targets(); got = {}
for folder in sys.argv[1].split(","):
    for p in sorted(Path(folder).glob("*.json")): k, e = p.stem.rsplit("_", 1); got.setdefault(k, {})[e] = json.loads(p.read_text())["numbers"]
print({k: len(v) for k, v in got.items()}); print(f"{'group':14s}" + "".join(f"{k:>16s}" for k in got) + "   (each eye, mean eye)"); tot = {k: [[], []] for k in got}
for g in groups:
    if g == "length": continue
    row = f"{g:14s}"
    for k, v in got.items():
        q = [np.array(r.get(g, [np.nan] * len(m[g])), float) for r in v.values()]; one = float(np.nanmean([rms((a - m[g]) / sd[g]) for a in q])); mean = rms((np.nanmean(q, 0) - m[g]) / sd[g]); tot[k][0].append(one); tot[k][1].append(mean); row += f"{one:9.2f}{mean:7.2f}"
    print(row)
print(f"{'mean':14s}" + "".join(f"{np.nanmean(tot[k][0]):9.2f}{np.nanmean(tot[k][1]):7.2f}" for k in got))
for g in (sys.argv[2].split(",") if len(sys.argv) > 2 else []):
    print(g, "\n   prints", np.round(m[g], 3)); [print(f"   {k:7s}", np.round(np.nanmean([np.array(r[g], float) for r in v.values()], 0), 3)) for k, v in got.items()]
