"""zone.py : the light of still tissue by um from the ellipsoid zone, by the rule by which TISSUE was read (tail.py). Numbers only."""
import numpy as np; np.set_printoptions(precision=1,suppress=True,linewidth=180)
src=open('tail.py').read().split("print('static intensity")[0]; exec(src)
v=s
for lo,hi in ((.6,1.3),(.3,.6),(.6,.9),(.9,1.3)):
    ring=(r>lo)&(r<hi); st=static&ring if static.shape==r.shape else ring
    U=np.arange(-42,40,2.); out=[]
    for um in U:
        a=np.clip(ez+um/1.74,0,v.shape[2]-2); i=a.astype(int); w=a-i; x=np.take_along_axis(v,i[...,None],2)[...,0]*(1-w)+np.take_along_axis(v,(i+1)[...,None],2)[...,0]*w; out.append(np.median(x[st]))
    print(lo,hi,st.sum()); print(np.c_[U,out].T)
