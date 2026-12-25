import sys; sys.path[:0]=["/dev/shm/look2"]
import oriented_now as O, numpy as np
from haze_get import get, C
names=["u%d"%q for q in (10,20,30,40,60,80,100,130)]+["v%d"%q for q in (10,20,30,40,50,60,80,100,130)]+["s0","s40","s80","s120"]+["c25","c40","c70","c120"]
print("".ljust(10)+" ".join(n.rjust(5) for n in names)); P=[]
for n,p in (("sacconi",C+"/look10_reader_kit/real/real_1.png"),("singer",C+"/look10_reader_kit/real/real_2.png"),("terheyden",C+"/controls_19/terheyden.png"),("zheng",C+"/controls_19/zheng.png")):
    r=O.row(get(p),lo=250); P.append(r); print(n.ljust(10)+" ".join(f"{100*v:5.0f}" for v in r))
print("mean".ljust(10)+" ".join(f"{100*v:5.0f}" for v in np.mean(P,0)))
for a in sys.argv[1:]: n,p=a.split(":"); r=np.mean([O.row(get(p.replace("*",e)),lo=250) for e in ("2001","2005","6001")],0); print(n.ljust(10)+" ".join(f"{100*v:5.0f}" for v in r))
