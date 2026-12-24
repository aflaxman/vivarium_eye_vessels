import sys; sys.argv, F = sys.argv[:1], sys.argv[1:]
from pathlib import Path
import numpy as np
exec(open('/dev/shm/look2/under.py').read().split("P={")[0])
R=[row(C+u,C+d) for u,d in (("/look10_reader_kit/real/real_1.png","/controls_deep/sacconi.png"),("/look10_reader_kit/real/real_2.png","/controls_deep/singer.png"),("/controls_19/terheyden.png","/controls_deep/terheyden.png"),("/controls_19/zheng.png","/controls_deep/zheng.png"))]
print("brightness above up to",E[1:],": mean | 90th percentile of the deep picture there"); show=lambda n,o: print(n.ljust(12)," ".join("%.2f"%v for v in o[:,1]),"|"," ".join("%.2f"%v for v in o[:,2]))
show("prints",np.nanmean(np.array(R),0))
for f in F:
    V={}
    for p in sorted(Path(f).glob("*_deep.png")): n,e=p.stem.replace("_deep","").rsplit("_",1); V.setdefault(n,[]).append(row(str(p.with_name(f"{n}_{e}.png")),str(p)))
    for n,o in V.items(): show(n,np.nanmean(np.array(o),0))
