import os,sys,pickle,json; os.environ["LOOK2_SRC"]="/dev/shm/look2/src_v"; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from whole_camera import camera_of, scene_of
from cs_runs import base_camera
from vivarium_eye_vessels.octa import acquire
os.environ["CAMERA"]="/dev/shm/look2/camera3.json"
cam=camera_of({**base_camera(),**json.load(open('/dev/shm/look2/camera3.json'))})
for e in ("123","127"):
    net=pickle.load(open(f"/dev/shm/look2/fin/fin_{e}.pkl","rb")); sc=scene_of(net,cam); n=sc.grid.a_scans; c=sc.grid.centre_mm
    xs=(np.arange(n)+.5)/n*3-1.5; X,Y=np.meshgrid(c[0]+xs,c[1]-xs); r=np.hypot(X,Y)
    for s in ("superficial","deep"):
        t=acquire._tissue_of_slab_um(sc,s); print(e,s," ".join("%4.0f"%t[(r>=a)&(r<b)].mean() for a,b in ((0,.1),(.1,.2),(.2,.3),(.3,.4),(.4,.5),(.5,.6),(.6,.8),(.8,1.),(1.,1.3),(1.3,1.6),(1.6,2.))))
