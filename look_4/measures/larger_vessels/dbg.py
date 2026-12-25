import sys, dataclasses, numpy as np
sys.path.insert(0,"tests")
from test_octa_forms import *
from octa_helpers import *
device = with_feet(small("angiovue_6mm_hd", smooth_px=0.0), 0.3, 40.0)
device = dataclasses.replace(device, display=dataclasses.replace(device.display, black=0.0, gamma=1.0, levels=256, jpeg_quality=None))
made = build_scene(*with_risers(network([vessel((0.0, 0.0), 0.0, 8.0, 50.0)]), RISERS), FLAT, device)
plans=[planted(events=[event(line=20, step_um=(15.0,-10.0), hold=30, strength=0.0, gain=0.4)], blinks=[{"line":56,"lines":6}]),planted(events=[event(line=40, step_um=(-10.0,20.0), hold=40, strength=0.0)])]
shot=scan_with(made,5,Acquisition(speckle=0.0,background=0.0,tails=0.0),plans)
x,y=places_of_the_a_scans(); grey=np.zeros((100,100))
for n,(one,plan) in enumerate(zip(shot.record["volumes"],plans)):
    s=one["shift_px"]; left=np.where(plan.blink,0.0,plan.gain); print(n,one["fast_axis"],"shift rows",np.unique(s[:,50].reshape(-1,2),axis=0).tolist(),"cols",np.unique(s[50].reshape(-1,2),axis=0).tolist(),"left",np.unique(left))
    g=at_feet_by_hand(0.3,40.0,x+.0025*s[...,0],y+.0025*s[...,1]); grey+=g*(left[:,None] if n==0 else left[None,:])/2
h=255*np.clip(grey/float(shot.record["white"]),0,1); d=np.abs(shot.images["deep"]-h); b=shot.linear["deep"]==0; bad=b&(d>1); r,c=np.nonzero(bad); print("bad rows",np.unique(r),"cols",c.min(),c.max()); i=np.argmax(np.where(b,d,0)); print(np.unravel_index(i,(100,100)),shot.images["deep"].ravel()[i],h.ravel()[i]); print("feet",made.slabs["deep"].feet, "reflectance",np.unique(shot.record["reflectance_log10"]).tolist()[:4],"gain",np.unique(shot.record["line_gain"]))
