"""Where the deep picture is hazy: the local contrast of its fine structure (26 to 60 um, spread over a window of 60 um sigma, over the local mean) and its local floor (30th percentile over 90 um over the mean of the field), against the superficial picture of the same scan at several widths, and against the distance from the rim. python haze_where.py NAME=SUP|DEEP ..."""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from scipy import ndimage as nd
from haze_get import get, C
from grain_mid import middle
yy,xx=np.mgrid[:300,:300]; CORNER=(yy<45)&(xx<45)
def maps(sup,deep):
    d=np.asarray(deep,float); s=np.asarray(sup,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); E=np.minimum.reduce([yy,xx,299-yy,299-xx]); f=(~CORNER)&(r>200)&(E>=8); w=f.astype(float)
    lm=lambda a,k: nd.gaussian_filter(a*w,k)/np.maximum(nd.gaussian_filter(w,k),.2); g=d/d[f].mean(); b=nd.gaussian_filter(g,.9)-nd.gaussian_filter(g,2.6); con=np.sqrt(lm(b**2,6.)); mean=lm(g,6.); floor=nd.percentile_filter(np.where(f,g,np.nan_to_num(g)),30,size=11); floor=lm(floor,3.)
    S={k:nd.gaussian_filter(s/np.percentile(s[f],99.5),k) for k in (1.5,4.,8.,15.)}; return f,r,con/mean,con,mean,floor,S
def corr(a,b,f): return float(np.corrcoef(a[f],b[f])[0,1])
if __name__=="__main__":
    print("spread over the field of: contrast/mean, contrast, mean, floor | contrast/mean with the superficial picture under 15, 40, 80, 150 um | floor with it | mean with it | contrast/mean with the mean, with the floor")
    R=[]
    for a in sys.argv[1:]:
        q,p=a.split("="); s,d=p.split("|"); f,r,cm,c,m,fl,S=maps(get(s),get(d)); v=[cm[f].std()/cm[f].mean(),c[f].std()/c[f].mean(),m[f].std()/m[f].mean(),fl[f].std()]+[corr(cm,S[k],f) for k in S]+[corr(fl,S[k],f) for k in S]+[corr(m,S[k],f) for k in S]+[corr(cm,m,f),corr(cm,fl,f)]; R.append((q,v)); print(f"{q:12s} "+" ".join(f"{x:.3f}" for x in v[:4])+" | "+" ".join(f"{x:5.2f}" for x in v[4:8])+" | "+" ".join(f"{x:5.2f}" for x in v[8:12])+" | "+" ".join(f"{x:5.2f}" for x in v[12:16])+" | "+" ".join(f"{x:5.2f}" for x in v[16:]))
