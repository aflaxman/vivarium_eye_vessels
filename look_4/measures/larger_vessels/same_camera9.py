"""Whether the package's own forms give the picture of the trial camera with both greys: python same_camera9.py NET_PREFIX EYE START.json"""
import sys,json; A=list(sys.argv); sys.path[:0]=["/dev/shm/look2"]
import dataclasses, numpy as np
import cal8
from cal8 import *
from whole_camera import camera_of, scene_of, acquire, Acquisition
from numbers14 import as_print
base,eye=A[1],int(A[2]); cal.BASES[base]=base; x=json.load(open(A[3])); x.update({"mid.patch":0.0,"shape.middle":1.0,"shape.deep":1.0,"shape.arms":1.0})
s=settings({k:float(v) for k,v in x.items() if k in P}); one=picture5(dict(s),base,eye)
q={k:v for k,v in s.items() if not k.startswith(("shape.","haze.","halo.","patch.","mid.","arm.","own.")) and k not in ("lower","veil","cap")}; q.update({"removal_veil":x["haze.0"],"removal_veil_um":x["haze.1"],"removal_veil_power":x["haze.2"],"removal_background":[x["own.0"],x["own.1"]]})
cam=camera_of(q); net=cal._net(base,eye,{}); p=acquire.acquire(scene_of(net,cam),7000+eye,Acquisition(),slabs=("superficial","deep")).images
for n,a in zip(("superficial","deep"),one): b=as_print(p[n]); d=abs(a.astype(float)-b.astype(float)); print(eye,n,"greatest difference",d.max(),"mean",d.mean().round(4),"mean grey",b.mean().round(2))
