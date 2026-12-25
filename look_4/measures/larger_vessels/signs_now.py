"""The signs that parts_now.py found, for several versions beside the four published deep pictures. python signs_now.py NAME:PATTERN:EYES ..."""
import sys; sys.path[:0]=["/dev/shm/look2"]
from parts_now import *
T=[("in 2.2 elong","in0-80 ridge 2.2 elong"),("in 3.2 elong","in0-80 ridge 3.2 elong"),("in 2.2 along","in0-80 ridge 2.2 along rim"),("in 3.2 along","in0-80 ridge 3.2 along rim"),("in p97","in0-80 p97"),("in p90","in0-80 p90"),("in p75","in0-80 p75"),("in p50","in0-80 p50"),("in black","in0-80 black"),("in b1.0 sd","in0-80 band 1.0 sd"),("in b2.2 sd","in0-80 band 2.2 sd"),
   ("mid black","in80+ black"),("mid mean","in80+ mean"),("mid p97","in80+ p97"),("mid b2.2 sd","in80+ band 2.2 sd"),
   ("rim .7 top","rim0-150 ridge 0.7 top"),("rim p50","rim0-150 p50"),("rim p97","rim0-150 p97"),("rim mean","rim0-150 mean"),("rim coh.7","rim0-150 coh 0.7"),("rim b3.2","rim0-150 band 3.2 sd"),("rim 3.2 el","rim0-150 ridge 3.2 elong"),("rim 2.2 al","rim0-150 ridge 2.2 along rim"),
   ("out b3.2","outer band 3.2 sd"),("out b4.7","outer band 4.7 sd"),("out bands","outer bands 3.2-4.7"),("out 1.0 al","outer ridge 1.0 along rim"),("out p50","outer p50"),("out p97","outer p97")]
A=[stats(get(C+f"/controls_deep/{q}.png")) for q in ("sacconi","singer","terheyden","zheng")]; V=[]
for a in sys.argv[1:]: q,p,e=a.split(":"); V.append((q,[stats(get(p.replace("*",x))) for x in e.split(",")]))
print(" "*13+"  sacc   sing   terh   zhen |"+" ".join(q.rjust(7) for q,_ in V))
for s,k in T: print(s.ljust(13)+" ".join(f"{r[k]:6.3f}" for r in A)+" | "+" ".join(f"{np.mean([r[k] for r in v]):7.3f}" for _,v in V))
