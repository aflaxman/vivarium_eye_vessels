"""Reduced scattering coefficients of the deep pictures, by region: what parts the published pictures from versions of mine, at which size and direction: python scatter.py OUT.json NAME=PATTERN ...  (PATTERN with * for the eye; "published" is always there)"""
import sys, json, glob; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from greys2 import at_the_tissue
from make_wholes_jpg import grey
from grain_mid import middle
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/"
SPEC=json.load(open(T+"/spec_deep_12.json")); REAL=SPEC["real"]; REF=grey(SPEC["greys"])
n,pad=300,60; yy,xx=np.mgrid[:n,:n]; CORNER=(yy<40)&(xx<40); E=np.minimum.reduce([yy,xx,n-1-yy,n-1-xx]); N=n+2*pad
k=2*np.pi*np.fft.fftfreq(N); KY,KX=np.meshgrid(k,k,indexing="ij"); L=8; LAM=[3.4,4.8,6.7,9.5,13.5,19.]; LAM2=[9.5,13.5,19.,27.,38.,54.]
def bank(lams):
    out={}
    for lam in lams:
        k0=2*np.pi/lam; s=.3*lam; sp=.6*lam
        for l in range(L):
            t=np.pi*l/L; a=KX*np.cos(t)+KY*np.sin(t); b=-KX*np.sin(t)+KY*np.cos(t); g=np.exp(-((a-k0)**2*s**2+(b*sp)**2)/2); z=np.exp(-(a**2*s**2+(b*sp)**2)/2); out[lam,l]=g-np.exp(-(k0*s)**2/2)*z
    return out
B1,B2=bank(LAM),bank(LAM2)
def stats(p):
    d=at_the_tissue(p,REF).astype(float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); base=(~CORNER)&(E>=6); R={"rim":base&(r>=0)&(r<400),"field":base&(r>=400)}
    q=np.sqrt(d); q=np.pad(q-q[base&(r>0)].mean(),pad,mode="reflect"); F=np.fft.fft2(q); o={}
    U={key:np.abs(np.fft.ifft2(F*f)) for key,f in B1.items()}; crop=lambda a:a[pad:-pad,pad:-pad]
    for g,w in R.items():
        s1={lam:np.mean([crop(U[lam,l])[w].mean() for l in range(L)]) for lam in LAM}; tot=sum(s1.values())
        for lam in LAM: o[f"{g} s1 {lam*10:.0f}"]=s1[lam]/tot
        o[f"{g} sum"]=tot
    for lam in LAM:
        if lam<4: continue
        FU=[np.fft.fft2(np.pad(crop(U[lam,l]),pad,mode="reflect")) for l in range(L)]
        for lam2 in LAM2:
            if lam2<1.35*lam: continue
            for dl,name in ((0,"across"),(2,"skew"),(4,"along")):
                V=[]
                for l in range(L):
                    v=np.abs(np.fft.ifft2(FU[l]*B2[lam2,(l+dl)%L])); 
                    if dl==2: v=(v+np.abs(np.fft.ifft2(FU[l]*B2[lam2,(l-dl)%L])))/2
                    V.append(crop(v))
                for g,w in R.items(): o[f"{g} s2 {lam*10:.0f}>{lam2*10:.0f} {name}"]=np.mean([V[l][w].mean() for l in range(L)])/np.mean([crop(U[lam,l])[w].mean() for l in range(L)])
    for g,w in R.items():   # direction: how far one direction leads at a place, and how much of it is about the fovea
        for lam in (4.8,6.7):
            A=np.array([nd.gaussian_filter(crop(U[lam,l]),4.) for l in range(L)]); z=(A*np.exp(2j*np.pi*np.arange(L)/L)[:,None,None]).sum(0)/A.sum(0); o[f"{g} lead {lam*10:.0f}"]=np.abs(z)[w].mean()
            y0,x0=nd.center_of_mass(m); th=np.arctan2(yy-y0,xx-x0); o[f"{g} radial {lam*10:.0f}"]=(z*np.exp(-2j*th)).real[w].mean()
    fine=nd.gaussian_filter(d,.7)-nd.gaussian_filter(d,2.6); lo=lambda a,s: nd.gaussian_filter(a*(base&(r>0)),s)/np.maximum(nd.gaussian_filter((base&(r>0)).astype(float),s),.1); con=np.sqrt(lo(fine**2,4.)); mean=lo(d,4.)
    prof=[(0,100),(100,200),(200,350),(350,500),(500,700),(700,950)]; w0=base&(r>200)
    for a,b in prof: w=base&(r>=a)&(r<b); o[f"mean {a}-{b}"]=mean[w].mean()/mean[w0].mean(); o[f"contrast {a}-{b}"]=(con/mean)[w].mean()/(con/mean)[w0].mean(); o[f"bright {a}-{b}"]=np.percentile(nd.gaussian_filter(d,.7)[w],95)/np.percentile(nd.gaussian_filter(d,.7)[w0],95)
    o["middle mm2"]=m.sum()*um*um/1e6
    return o
if __name__=="__main__":
    out=sys.argv[1]; sets={"published":{a:stats(grey(b)) for a,b in REAL.items()}}
    for a in sys.argv[2:]:
        name,pat=a.split("="); sets[name]={f:stats(grey(f)) for f in sorted(glob.glob(pat)) if not f.endswith("export.png")}; print(name,len(sets[name]),flush=True)
    json.dump(sets,open(out,"w"))
