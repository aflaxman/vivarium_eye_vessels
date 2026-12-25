"""Which plain statistic of a deep picture separates the four published ones from the simulated ones most, by zone (outer field, 0-150 um outside the rim, 0-80 um inside it, the rest of the middle). A search for signs, not a measure of likeness. python parts_now.py PATTERN:EYES [top]"""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45); E=np.minimum.reduce([yy,xx,299-yy,299-xx])
S=(.7,1.0,1.5,2.2,3.2,4.7)
def stats(d):
    d=np.asarray(d,float); m,um=middle(d/255.); out_=nd.distance_transform_edt(~m)*um; in_=nd.distance_transform_edt(m)*um; f=(~CORNER)&(out_>400)&(E>6); w=d[f].mean(); d=d/w; sg=nd.gaussian_filter(np.where(m,-in_,out_),3.0); gy,gx=np.gradient(sg); n=np.hypot(gy,gx)+1e-9; gy,gx=gy/n,gx/n
    Z={"outer":f,"rim0-150":(~CORNER)&(out_>0)&(out_<=150)&(E>6),"in0-80":m&(in_<=80),"in80+":m&(in_>80)}; R={}
    prev=d; bands={}
    for s in S:
        g=nd.gaussian_filter(d,s); b=prev-g; prev=g; bands[s]=b
        H=[nd.gaussian_filter(d,s,order=o)*s*s for o in ((2,0),(1,1),(0,2))]; r=np.sqrt((H[0]-H[2])**2+4*H[1]**2); l1=-(H[0]+H[2]-r)/2; l2=-(H[0]+H[2]+r)/2
        tt=H[0]*gx**2-2*H[1]*gx*gy+H[2]*gy**2; nn=H[0]*gy**2+2*H[1]*gx*gy+H[2]*gx**2
        J=[nd.gaussian_filter(a*b_,2.5*s) for a,b_ in ((nd.gaussian_filter(d,s,order=(1,0)),)*2,(nd.gaussian_filter(d,s,order=(1,0)),nd.gaussian_filter(d,s,order=(0,1))),(nd.gaussian_filter(d,s,order=(0,1)),)*2)]
        coh=np.sqrt((J[0]-J[2])**2+4*J[1]**2)/(J[0]+J[2]+1e-9)
        for z,k in Z.items():
            v=b[k]; sd=v.std(); R[f"{z} band {s} sd"]=sd; R[f"{z} band {s} skew"]=((v-v.mean())**3).mean()/sd**3; R[f"{z} band {s} kurt"]=((v-v.mean())**4).mean()/sd**4
            hi=l1[k]; t=np.percentile(hi,80); q=hi>t; R[f"{z} ridge {s} elong"]=(l2[k][q]/hi[q]).mean(); R[f"{z} ridge {s} top"]=np.percentile(hi,97)/np.percentile(hi,60)
            R[f"{z} ridge {s} along rim"]=(nn[k][q]**2).mean()/((nn[k][q]**2).mean()+(tt[k][q]**2).mean()); R[f"{z} coh {s}"]=coh[k].mean(); R[f"{z} coh {s} sd"]=coh[k].std()
    for z,k in Z.items():
        v=d[k]; R[f"{z} mean"]=v.mean(); R[f"{z} black"]=(v*w<=1).mean()
        for p in (25,50,75,90,97): R[f"{z} p{p}"]=np.percentile(v,p)
        a=[np.abs(bands[s]) for s in S]
        for i in range(len(S)-1): R[f"{z} mags {S[i]}-{S[i+1]}"]=np.corrcoef(a[i][k],a[i+1][k])[0,1]
        for i in range(len(S)-1): R[f"{z} bands {S[i]}-{S[i+1]}"]=np.corrcoef(bands[S[i]][k],bands[S[i+1]][k])[0,1]
    return R
if __name__=="__main__":
    p,e=sys.argv[1].split(":"); top=int(sys.argv[2]) if len(sys.argv)>2 else 40
    A=[stats(get(C+f"/controls_deep/{q}.png")) for q in ("sacconi","singer","terheyden","zheng")]; B=[stats(get(p.replace("*",x))) for x in e.split(",")]
    rows=[]
    for k in A[0]:
        a=np.array([r[k] for r in A]); b=np.array([r[k] for r in B]); s=np.sqrt((a.var(ddof=1)*3+b.var(ddof=1)*(len(b)-1))/(len(b)+2)); gap=max(a.min()-b.max(),b.min()-a.max()); rows.append((abs(a.mean()-b.mean())/max(s,1e-9),gap>0,k,a,b))
    rows.sort(key=lambda r:-r[0]); print(len(rows),"statistics; clear gap between the two groups:",sum(r[1] for r in rows))
    for d,g,k,a,b in rows[:top]: print(f"{d:5.1f} {'gap' if g else '   '} {k:30s} real "+" ".join(f"{v:7.3f}" for v in a)+f"   mine {b.mean():7.3f} ({b.min():.3f} to {b.max():.3f})")
