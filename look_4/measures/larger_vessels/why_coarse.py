"""What the patches of 113 to 320 um of a deep picture follow: the band-passed picture regressed on band-passed maps of the network (mm of vessel by kind, weighted by lumen or not, in the depth of the slab). python why_coarse.py PICTURE_PREFIX NET_PREFIX EYES TOP_UM"""
import sys,os,pickle; os.environ["LOOK2_SRC"]="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",os.environ["LOOK2_SRC"]]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
from greys2 import at_the_tissue
from bands_now import REF, yy, xx, CORNER
PAD=60; n=300+2*PAD; fr=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n),indexing="ij"))
def band(g,a,b): c=np.sqrt(a*b)/10; B=np.exp(-.5*(np.log(np.maximum(fr,1e-9)*c)/(.5*np.log(b/a)))**2); return np.real(np.fft.ifft2(np.fft.fft2(np.pad(g,PAD))*B))[PAD:-PAD,PAD:-PAD]
def maps(net,power):
    nd_,sg,meta,grid=net; cx,cy=meta["field"]["centre"]; X,Y=(nd_.x.to_numpy()-cx+1.5)*100,(1.5-(nd_.y.to_numpy()-cy))*100; A,B=sg.a.to_numpy(),sg.b.to_numpy(); L=np.hypot(X[A]-X[B],Y[A]-Y[B])*10; mx,my=.5*(X[A]+X[B]),.5*(Y[A]+Y[B]); role,bed=sg.role.to_numpy(),sg.bed.to_numpy(); r=sg.radius.to_numpy()*2e3; w=L*(r/7.)**power; ok=(mx>=0)&(my>=0)&(mx<300)&(my<300); K={"deep lines":(bed==3)&(role!=3),"crowns":(bed==3)&(role==3),"middle":bed==2,"between":(bed==4)}; out={}
    for k,m in K.items(): h=np.zeros((300,300)); q=m&ok; np.add.at(h,(my[q].astype(int),mx[q].astype(int)),w[q]); out[k]=nd.gaussian_filter(h,1.0)
    return out
if __name__=="__main__":
    P,N,E=sys.argv[1:4]; power=float(os.environ.get("POWER","1")); print("share of the variance of the patches that single maps and all of them explain; coefficients (all standardised)")
    for lo,hi in ((113,160),(160,226),(226,320)):
        R=[]; 
        for e in E.split(","):
            d=at_the_tissue(np.clip(np.rint(get(f"{P}{e}_deep.png")),0,255).astype(np.uint8),REF).astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); ed=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>300)&(ed>=8); y=band(np.where(f,d/d[f].mean()-1,0.),lo,hi)[f]
            M=maps(pickle.load(open(f"{N}{e}.pkl","rb")),power); Z={k:band(np.where(f,v-v[f].mean(),0.),lo,hi)[f] for k,v in M.items()}; Q=np.stack([z/z.std() for z in Z.values()],1); y=y/y.std(); one=[np.corrcoef(y,Q[:,k])[0,1]**2 for k in range(Q.shape[1])]; b,_,_,_=np.linalg.lstsq(Q,y,rcond=None); R.append(one+[1-((y-Q@b)**2).mean()]+list(b))
        R=np.mean(R,0); k=len(Z); print(f"{lo}-{hi} um: "+", ".join(f"{q} {v:.2f}" for q,v in zip(Z,R[:k]))+f" | all {R[k]:.2f} | b "+" ".join(f"{v:.2f}" for v in R[k+1:]))
