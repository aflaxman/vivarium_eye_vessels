"""Mean-eye table of deep trials: python dt_table.py KIND,KIND [FOLDER]"""
import json,sys; sys.path[:0]=['/dev/shm/look2',"/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
from pathlib import Path
import numpy as np
from cs_fit2 import targets
from deep_fit import rms
m,sd,G=targets()["deep"]; got={}; F=Path(sys.argv[2] if len(sys.argv)>2 else '/dev/shm/look2/dt1_deep')
for p in sorted(F.glob('*.json')): k,e=p.stem.rsplit("_",1); got.setdefault(k,{})[e]=json.loads(p.read_text())["numbers"]
K=[k for k in sys.argv[1].split(",") if k in got]; eyes=sorted(set.intersection(*[set(got[k]) for k in K])); print(eyes); print(" "*13+"".join(f"{k:>8s}" for k in K)); T={k:[[],[]] for k in K}
for g in G:
    r=f"{g:13s}"
    for k in K:
        q=[np.array(got[k][e][g],float) for e in eyes]; a=rms((np.nanmean(q,0)-m[g])/sd[g]); T[k][0].append(a); T[k][1].append(np.nanmean([rms((v-m[g])/sd[g]) for v in q])); r+=f"{a:8.2f}"
    print(r)
print("mean eye     "+"".join(f"{np.mean(T[k][0]):8.2f}" for k in K)); print("each eye     "+"".join(f"{np.mean(T[k][1]):8.2f}" for k in K)); print("mm a mm2     "+"".join(f"{np.mean([got[k][e]['length'][0] for e in eyes]):8.1f}" for k in K))
