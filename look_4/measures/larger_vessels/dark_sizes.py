"""The area within the inner edge of the deep bed's lines by the seed of an eye alone, against the dark middle of finished pictures"""
import sys, glob; WT="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; sys.path[:0]=[WT,"/dev/shm/look2"]
import numpy as np
from vivarium_eye_vessels.retina import layers
def of(seed):
    m=layers.Layers.of_seed(int(seed),params=layers.SIDE_TREE_LAYERS); q=m.inner_edge(m.params["rise_dcp"][2],.032); q=q[:,:2]; r=np.hypot(*q.T); t=np.arctan2(q[:,1],q[:,0]); g=r+.045+.13*np.cos(t)**2; x,y=g*np.cos(t),g*np.sin(t); a=lambda x,y: abs(np.sum(x*np.roll(y,-1)-y*np.roll(x,-1)))/2
    return a(*q.T),a(x,y),np.ptp(x),np.ptp(y)
if __name__=="__main__":
    dark={186:.81,187:.96,188:.55,189:1.37,190:.93,191:1.17,192:.92,193:1.01,194:.65}; A={e:of(e) for e in dark}; [print(e,"edge",round(A[e][0],2),"lines from",round(A[e][1],2),"dark",dark[e]) for e in dark]
    k=np.polyfit([A[e][1] for e in dark],list(dark.values()),1); print("dark = %.3f x + %.3f"%tuple(k),"correlation",round(np.corrcoef([A[e][1] for e in dark],list(dark.values()))[0,1],3))
    S={e:of(e) for e in range(195,261)}; v={e:k[0]*S[e][1]+k[1] for e in S}; print("mean of 66 eyes",round(np.mean(list(v.values())),2),"sd",round(np.std(list(v.values())),2)); print("in 1.05 to 1.40:",{e:round(x,2) for e,x in v.items() if 1.05<=x<=1.40})
