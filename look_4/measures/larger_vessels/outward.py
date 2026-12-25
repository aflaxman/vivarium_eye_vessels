"""How a deep (or upper) picture changes from the rim of its dark middle outwards: in bins of the distance from the rim (um) the mean grey (field = 1), the contrast (sd over mean at 20 to 60 um), the energy at 48, 67, 95, 135 and 190 um as shares of their sum, the mean gap (um) between lines (twice the mean distance from the dark pixels to the nearest ridge), and the share of dark pixels: python outward.py up|deep NAME=PATTERN ..."""
import sys, os, glob; from scatter_up import *
import scatter
from haze_fit import pairs
LS=[4.8,6.7,9.5,13.5,19.]; BB=scatter.bank(LS); BI=[(0,100),(100,200),(200,350),(350,550),(550,800),(800,1200)]
def row(d,inner=None):
    d=np.asarray(d,float); m,um=middle(d/255.); r=np.where(m,-1.,nd.distance_transform_edt(~m)*um); base=(~CORNER)&(E>=6)&(r>=0); g=d/d[base&(r>150)].mean(); q=np.sqrt(d); q=np.pad(q-q.mean(),pad,mode="reflect"); F=np.fft.fft2(q); A={}
    for lam in LS: A[lam]=np.sqrt(sum(np.abs(np.fft.ifft2(F*BB[lam,l]))[pad:-pad,pad:-pad]**2 for l in range(8)))
    s=nd.gaussian_filter(g,1.); gy,gx=np.gradient(s); gyy,gyx=np.gradient(gy); gxy,gxx=np.gradient(gx); t=np.sqrt(((gxx-gyy)/2)**2+gxy**2); lo=(gxx+gyy)/2-t; a=.5*np.arctan2(2*gxy,gxx-gyy); n=(np.cos(a+np.pi/2),np.sin(a+np.pi/2))
    from scipy.ndimage import map_coordinates as mc
    Y,X=np.mgrid[:300,:300]; # ridge: a maximum across the line
    ax=np.where(gxx<gyy,1.,0.); vx,vy=np.cos(a),np.sin(a); e1=gxx*vx*vx+2*gxy*vx*vy+gyy*vy*vy; nx,ny=np.where(e1<(gxx+gyy)/2,vx,-vy),np.where(e1<(gxx+gyy)/2,vy,vx); up=mc(s,[Y+ny,X+nx],order=1,mode="nearest"); dn=mc(s,[Y-ny,X-nx],order=1,mode="nearest"); ridge=(s>=up)&(s>dn)&(lo<-.02)&(s>.55); dist=nd.distance_transform_edt(~ridge)*10.; b=nd.gaussian_filter(g,.8)-nd.gaussian_filter(g,3.); o=[]
    for p,c in BI:
        w=base&(r>=p)&(r<c)
        if w.sum()<150: o.append([np.nan]*9); continue
        en=np.array([A[l][w].mean() for l in LS]); o.append([g[w].mean(),b[w].std()/g[w].mean(),*(en/en.sum()),4*dist[w].mean(),(g[w]<.35).mean()])
    return np.array(o)
if __name__=="__main__":
    P=[p[1] if sys.argv[1]=="deep" else p[0] for p in pairs.values()]; V={"published":[row(grey(p)) for p in P]}
    for a in sys.argv[2:]: n0,p=a.split("="); V[n0]=[row(grey(f)) for f in sorted(glob.glob(p))]
    H=["mean","contrast","48","67","95","135","190","gap","dark"]
    for i,h in enumerate(H):
        print(h.ljust(9),"  ".join(f"{p}-{c}" for p,c in BI))
        for k,v in V.items(): z=np.array([x[:,i] for x in v]); print("  "+k.ljust(11)," ".join(f"{x:6.3f}" for x in np.nanmean(z,0)),"  sd"," ".join(f"{x:5.3f}" for x in np.nanstd(z,0,ddof=1)))
