"""rows over columns of prints and versions, both layers."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from haze_get import get, C
from tex_now import feats, W
A=sys.argv[1:]
def one(p): v=feats(np.nan_to_num(get(p))); return [v[f"rows over columns {w:.0f}"] for w in W]
G={}
for a in A:
    q,p=a.split("="); v=one(p); G.setdefault(q.rsplit("_",1)[0],[]).append(v); print(f"{q:24s} "+" ".join(f"{x:6.2f}" for x in v))
print(); [print(f"mean {q:19s} "+" ".join(f"{x:6.2f}" for x in np.mean(v,0))+"   sd "+" ".join(f"{x:5.2f}" for x in np.std(v,0,ddof=1))) for q,v in G.items() if len(v)>1]
