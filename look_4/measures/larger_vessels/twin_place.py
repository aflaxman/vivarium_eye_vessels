"""What the network has at the gathering places of a picture: python twin_place.py PICTURE NET.pkl OUT.png [which,which]"""
import sys, pickle; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2"]
import numpy as np
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from make_rank_hubs import places, grey
raw=grey(sys.argv[1]); nd,sg,meta,grid=pickle.load(open(sys.argv[2],"rb")); cx,cy=meta["field"]["centre"]; at=places(raw); W=[int(v) for v in sys.argv[4].split(",")] if len(sys.argv)>4 else range(len(at)); x,y=(nd.x.to_numpy()-cx)*1e3,(nd.y.to_numpy()-cy)*1e3; z=nd.depth.to_numpy()*1e3
fig,ax=plt.subplots(2,len(W),figsize=(5.2*len(W),10.4),squeeze=False); col={0:"#888",1:"#2a7",2:"#fa0",3:"#39f",4:"#d3d"}
for k,w in enumerate(W):
    r,c,s=at[w]; X,Y=(c+.5)*10-1500,1500-(r+.5)*10; h=200; print(w,"at",round(X),round(Y),"score",round(s,2))
    ax[0,k].imshow(raw,cmap="gray",vmin=0,vmax=255,extent=(-1500,1500,-1500,1500),interpolation="bicubic"); ax[0,k].set_xlim(X-h,X+h); ax[0,k].set_ylim(Y-h,Y+h); a,b=sg.a.to_numpy(),sg.b.to_numpy(); near=(np.abs(.5*(x[a]+x[b])-X)<h)&(np.abs(.5*(y[a]+y[b])-Y)<h)
    for q in (4,1,2,3,0):
        m=np.flatnonzero(near&(sg.bed.to_numpy()==q))
        if q==1 or q==4: m=m[sg.radius.to_numpy()[m]>.004]
        for i in m: ax[1,k].plot(x[[a[i],b[i]]],y[[a[i],b[i]]],color="#e22" if (q==3 and sg.role.to_numpy()[i]!=7) else col[q],lw=sg.radius.to_numpy()[i]*1e3*2*.9,alpha=.85,solid_capstyle="round")
    ax[1,k].set_xlim(X-h,X+h); ax[1,k].set_ylim(Y-h,Y+h); ax[1,k].set_aspect("equal"); ax[1,k].set_facecolor("#fff"); ax[0,k].set_title(f"{w}: {s:.2f}")
fig.tight_layout(); fig.savefig(sys.argv[3],dpi=60)
