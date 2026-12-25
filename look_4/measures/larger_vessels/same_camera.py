"""Whether the package's own forms give the picture of the trial camera: the same net, settings and seed through both. python same_camera.py NET_PREFIX EYE"""
import sys,json; A=list(sys.argv); sys.path[:0]=["/dev/shm/look2"]
import dataclasses, numpy as np
import cal7
from cal7 import *
from whole_camera import camera_of, scene_of, acquire, Acquisition
from numbers14 import as_print
base,eye=A[1],int(A[2]); cal.BASES[base]=base; x=json.load(open("/dev/shm/look2/x60.json")); x.update({"mid.patch":0.0,"shape.middle":1.0,"shape.deep":1.0,"shape.arms":1.0,"removal_grey":0.25,"haze.0":0.0001})
s=settings({k:float(v) for k,v in x.items() if k in P}); t=dict(s); t["removal_grey"]=0.0001; t["haze.0"]=0.25
one=picture5(t,base,eye)
q={k:v for k,v in s.items() if not k.startswith(("shape.","haze.","halo.","patch.","mid.","arm.","own.")) and k not in ("lower","veil","cap")}; q.update({"removal_grey_power":10.0,"removal_grey_um":35.0,"removal_background":[x["own.0"],x["own.1"]]})
cam=camera_of(q); net=cal._net(base,eye,{}); p=acquire.acquire(scene_of(net,cam),7000+eye,Acquisition(),slabs=("superficial","deep")).images
for n,a in zip(("superficial","deep"),one): b=as_print(p[n]); d=abs(a.astype(float)-b.astype(float)); print(n,"greatest difference",d.max(),"mean",d.mean().round(4),"mean grey",b.mean().round(2))
