"""A small field through the package for a quick look: python small_field.py EYE SIDE CX CY '{params}' OUT.pkl"""
import os,sys,json,time,pickle
os.environ["LOOK2_SRC"]=S="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0]=[L,S]
import numpy as np
from check14 import any_eye
from vivarium_eye_vessels.retina import capillaries, interchange
e,side,cx,cy,p,out=sys.argv[1:7]; state,nodes=any_eye(e); state={**state,"params":{**state["params"],"fine_axes":(3.6,3.6)}}; t=time.time()
net=capillaries.network(state,nodes,(float(cx),float(cy)),float(side),{"side_trees":1,"halo":1.5,**{k:tuple(v) if isinstance(v,list) else v for k,v in json.loads(p).items()}},flow=False); print("built in",round(time.time()-t),"s"); pickle.dump(net,open(out,"wb"))
nd,sg,meta,grid=net; L=np.hypot(nd.x.to_numpy()[sg.a]-nd.x.to_numpy()[sg.b],nd.y.to_numpy()[sg.a]-nd.y.to_numpy()[sg.b])
print({int(b):round(float(L[sg.bed==b].sum()),2) for b in sorted(sg.bed.unique())}); print(json.dumps(meta["side_trees"].get("lines_of_the_deep_bed",{}) if "side_trees" in meta else list(meta),default=str)[:900])
